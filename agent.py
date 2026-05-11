from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional, Dict, Any

try:
    import pdfplumber
except ImportError:  # graceful message for CLI users
    pdfplumber = None


@dataclass
class ProductMatrix:
    name: str = "Harina de Galleta Tuero"
    crude_protein_pct: float = 10.7
    crude_fat_pct: float = 8.0
    starch_pct: float = 48.0
    sugars_pct: float = 12.5
    crude_fiber_pct: float = 1.0
    moisture_pct: float = 9.0
    ash_pct: float = 2.0
    de_porcine_kcal_kg: float = 3720.0
    corn_de_porcine_kcal_kg: float = 3465.0
    wheat_de_porcine_kcal_kg: float = 3350.0


@dataclass
class MarketPrices:
    market_name: str
    corn_eur_t: float
    feed_wheat_eur_t: float
    molasses_eur_t: float
    fat_3_5_eur_t: float


@dataclass
class PricingResult:
    market_name: str
    corn_equivalent_value: float
    wheat_equivalent_value: float
    energy_base_value: float
    fat_gross_value: float
    molasses_sugar_gross_value: float
    technical_max_low: float
    technical_max_high: float
    client_interest_low: float
    client_interest_high: float
    commercial_low: float
    commercial_high: float
    reference_price: float
    rationale: str
    extracted_prices: Dict[str, float]


class NutriPricingTueroAgent:
    """Commercial-nutritional pricing agent for Harina de Galleta Tuero in pig feed."""

    def __init__(self, product: Optional[ProductMatrix] = None):
        self.product = product or ProductMatrix()

    @staticmethod
    def _parse_euro_number(value: str) -> float:
        clean = value.replace(".", "").replace(",", ".")
        return float(clean)

    @staticmethod
    def extract_text_from_pdf(pdf_path: str | Path) -> str:
        if pdfplumber is None:
            raise RuntimeError("pdfplumber is not installed. Run: pip install -r requirements.txt")
        pdf_path = Path(pdf_path)
        text_parts = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text_parts.append(page.extract_text() or "")
        return "\n".join(text_parts)

    def extract_barcelona_prices(self, pdf_path: str | Path) -> MarketPrices:
        """Extract key ingredients from a Llotja de Cereals de Barcelona PDF."""
        text = self.extract_text_from_pdf(pdf_path)

        patterns = {
            "corn_eur_t": r"(?im)^Maíz\s+Disponible\s+.*?\s(\d{1,3}(?:\.\d{3})*,\d{2})\s",
            "feed_wheat_eur_t": r"(?im)^Trigo forrajero\s+72 PE\s+Disponible\s+s/c/d\s+(\d{1,3}(?:\.\d{3})*,\d{2})\s",
            "fat_3_5_eur_t": r"(?im)^Grasa\s+3º/5º\s+Disponible\s+s/c/d\s+(\d{1,3}(?:\.\d{3})*,\d{2})\s",
            "molasses_eur_t": r"(?im)^Melaza Importación\s+Disponible\s+s/c/o Barcelona\s+(\d{1,3}(?:\.\d{3})*,\d{2})\s",
        }
        found: Dict[str, float] = {}
        missing = []
        for key, pattern in patterns.items():
            match = re.search(pattern, text)
            if match:
                found[key] = self._parse_euro_number(match.group(1))
            else:
                missing.append(key)

        if missing:
            raise ValueError(f"No he podido extraer estos precios del PDF: {', '.join(missing)}")

        return MarketPrices(market_name="Lonja de Barcelona", **found)

    def calculate(self, prices: MarketPrices) -> PricingResult:
        p = self.product
        corn_equiv = prices.corn_eur_t * p.de_porcine_kcal_kg / p.corn_de_porcine_kcal_kg
        wheat_equiv = prices.feed_wheat_eur_t * p.de_porcine_kcal_kg / p.wheat_de_porcine_kcal_kg
        energy_base = (corn_equiv + wheat_equiv) / 2

        # Gross nutrient values, shown for transparency. Not fully added to avoid double-counting energy.
        fat_gross = (p.crude_fat_pct / 100) * prices.fat_3_5_eur_t
        molasses_sugar_gross = (p.sugars_pct / 100) * prices.molasses_eur_t

        # Practical nutritionist-style adjustment:
        # Energy already captures much of the energetic contribution. Add only partial premiums for fat/sugars.
        added_value_low = 0.20 * fat_gross + 0.05 * molasses_sugar_gross
        added_value_high = 0.35 * fat_gross + 0.15 * molasses_sugar_gross

        technical_low = energy_base + added_value_low
        technical_high = energy_base + added_value_high

        # Client interest and commercial price include risk/variability/logistics/negotiation discounts.
        client_low = technical_low * 0.90
        client_high = technical_high * 0.93
        commercial_low = client_low * 0.96
        commercial_high = client_high * 0.96
        reference = round((commercial_low + commercial_high) / 2, 0)

        rationale = (
            f"Con maíz a {prices.corn_eur_t:.0f} €/t, trigo forrajero a {prices.feed_wheat_eur_t:.0f} €/t, "
            f"melaza a {prices.molasses_eur_t:.0f} €/t y grasa 3º/5º a {prices.fat_3_5_eur_t:.0f} €/t, "
            f"el valor energético de {p.name} se sitúa en torno a {energy_base:.0f} €/t. "
            f"La grasa incluida aporta un valor bruto de {fat_gross:.0f} €/t y los azúcares un valor bruto de "
            f"{molasses_sugar_gross:.0f} €/t, aunque se incorporan parcialmente para evitar doble conteo energético. "
            f"El precio comercial defendible queda en {commercial_low:.0f}-{commercial_high:.0f} €/t, "
            f"con referencia práctica de {reference:.0f} €/t."
        )

        return PricingResult(
            market_name=prices.market_name,
            corn_equivalent_value=round(corn_equiv, 2),
            wheat_equivalent_value=round(wheat_equiv, 2),
            energy_base_value=round(energy_base, 2),
            fat_gross_value=round(fat_gross, 2),
            molasses_sugar_gross_value=round(molasses_sugar_gross, 2),
            technical_max_low=round(technical_low, 2),
            technical_max_high=round(technical_high, 2),
            client_interest_low=round(client_low, 2),
            client_interest_high=round(client_high, 2),
            commercial_low=round(commercial_low, 2),
            commercial_high=round(commercial_high, 2),
            reference_price=reference,
            rationale=rationale,
            extracted_prices=asdict(prices),
        )

    def answer_from_pdf(self, pdf_path: str | Path) -> PricingResult:
        prices = self.extract_barcelona_prices(pdf_path)
        return self.calculate(prices)
