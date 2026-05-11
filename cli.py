import argparse
from agent import NutriPricingTueroAgent, MarketPrices

parser = argparse.ArgumentParser(description="NutriPricing Tuero CLI")
parser.add_argument("--pdf", help="PDF Lonja Barcelona")
parser.add_argument("--manual", action="store_true", help="Usar precios manuales")
parser.add_argument("--maiz", type=float, default=240)
parser.add_argument("--trigo", type=float, default=234)
parser.add_argument("--melaza", type=float, default=265)
parser.add_argument("--grasa", type=float, default=1080)
args = parser.parse_args()

agent = NutriPricingTueroAgent()
if args.pdf:
    result = agent.answer_from_pdf(args.pdf)
else:
    prices = MarketPrices("Mercado manual", args.maiz, args.trigo, args.melaza, args.grasa)
    result = agent.calculate(prices)

print("NutriPricing Tuero")
print("==================")
print(result.rationale)
print(f"\nPrecio referencia: {result.reference_price:.0f} €/t")
print(f"Rango comercial: {result.commercial_low:.0f}-{result.commercial_high:.0f} €/t")
