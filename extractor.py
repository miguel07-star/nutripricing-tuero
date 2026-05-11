import re
import pdfplumber


def normalize_number(value: str) -> float:
    value = value.strip()
    value = value.replace(".", "")
    value = value.replace(",", ".")
    return float(value)


def extract_text_from_pdf(pdf_file) -> str:
    text = ""

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text += "\n" + page_text

    return text


def find_price_by_pattern(text: str, patterns: list[str]):

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return normalize_number(match.group(1))

    return None


def detect_document_type(text: str):

    t = text.lower()

    if "llotja de cereals de barcelona" in t:
        return "barcelona_cereales"

    if "porcino" in t:
        return "porcino"

    if "vacuno" in t:
        return "vacuno"

    return "desconocido"


def extract_barcelona_feed_prices(text: str):

    prices = {}

    prices["maiz"] = find_price_by_pattern(text, [
        r"Ma[ií]z\s+Disponible\s+s/c/d\s+([0-9\.]+,[0-9]{2})",
    ])

    prices["trigo_forrajero"] = find_price_by_pattern(text, [
        r"Trigo\s+forrajero\s+72\s+PE\s+Disponible\s+s/c/d\s+([0-9\.]+,[0-9]{2})",
    ])

    prices["grasa_3_5"] = find_price_by_pattern(text, [
        r"Grasa\s+3[ºo°]/5[ºo°]\s+Disponible\s+s/c/d\s+([0-9\.]+,[0-9]{2})",
    ])

    prices["melaza"] = find_price_by_pattern(text, [
        r"Melaza\s+Importaci[oó]n\s+Disponible\s+s/c/o\s+Barcelona\s+([0-9\.]+,[0-9]{2})",
    ])

    missing = [k for k, v in prices.items() if v is None]

    if missing:
        raise ValueError(
            "No se encontraron precios para: "
            + ", ".join(missing)
        )

    return prices


def extract_prices_from_pdf(pdf_file):

    text = extract_text_from_pdf(pdf_file)

    doc_type = detect_document_type(text)

    if doc_type != "barcelona_cereales":
        raise ValueError(
            f"PDF incorrecto. Detectado: {doc_type}"
        )

    return extract_barcelona_feed_prices(text)