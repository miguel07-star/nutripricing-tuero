import streamlit as st
import pandas as pd

from extractor import extract_prices_from_pdf


# =========================
# Datos nutricionales Tuero
# =========================

TUERO = {
    "ed_porcino": 3720,
    "grasa": 0.08,
    "azucares": 0.125,
}

REFERENCIAS = {
    "ed_maiz": 3465,
    "ed_trigo": 3350,
}


# =========================
# Cálculo
# =========================

def calcular_precio_interes(prices: dict) -> dict:
    maiz = prices["maiz"]
    trigo = prices["trigo_forrajero"]
    grasa = prices["grasa_3_5"]
    melaza = prices["melaza"]

    valor_energia_maiz = maiz * TUERO["ed_porcino"] / REFERENCIAS["ed_maiz"]
    valor_energia_trigo = trigo * TUERO["ed_porcino"] / REFERENCIAS["ed_trigo"]
    valor_energia_base = (valor_energia_maiz + valor_energia_trigo) / 2

    valor_grasa_total = TUERO["grasa"] * grasa
    valor_melaza_total = TUERO["azucares"] * melaza

    # No sumamos toda la grasa y melaza para evitar doble contabilización energética.
    bonus_grasa = valor_grasa_total * 0.30
    bonus_melaza = valor_melaza_total * 0.15

    valor_tecnico = valor_energia_base + bonus_grasa + bonus_melaza

    # Descuento comercial por variabilidad, manejo y margen de negociación.
    precio_interes = valor_tecnico * 0.93
    precio_min = precio_interes * 0.96
    precio_max = precio_interes * 1.04

    return {
        "valor_energia_maiz": round(valor_energia_maiz, 2),
        "valor_energia_trigo": round(valor_energia_trigo, 2),
        "valor_energia_base": round(valor_energia_base, 2),
        "valor_grasa_total": round(valor_grasa_total, 2),
        "valor_melaza_total": round(valor_melaza_total, 2),
        "bonus_grasa": round(bonus_grasa, 2),
        "bonus_melaza": round(bonus_melaza, 2),
        "valor_tecnico": round(valor_tecnico, 2),
        "precio_interes": round(precio_interes, 2),
        "precio_min": round(precio_min, 2),
        "precio_max": round(precio_max, 2),
    }


def crear_argumento(prices: dict, result: dict) -> str:
    return (
        f"Con maíz a {prices['maiz']:.2f} €/t, trigo forrajero a "
        f"{prices['trigo_forrajero']:.2f} €/t, grasa 3º/5º a "
        f"{prices['grasa_3_5']:.2f} €/t y melaza a {prices['melaza']:.2f} €/t, "
        f"la Harina de Galleta Tuero presenta un valor técnico estimado de "
        f"{result['valor_tecnico']:.2f} €/t. El precio de interés recomendado "
        f"para porcino se sitúa alrededor de {result['precio_interes']:.2f} €/t, "
        f"con un rango comercial defendible entre {result['precio_min']:.2f} "
        f"y {result['precio_max']:.2f} €/t. El argumento principal es que no "
        f"compite solo contra cereal: aporta energía, grasa y azúcares, lo que "
        f"permite sustituir parcialmente cereal, grasa añadida y melaza."
    )


# =========================
# Interfaz Streamlit
# =========================

st.set_page_config(
    page_title="NutriPricing Tuero",
    page_icon="🌾",
    layout="wide",
)

st.title("NutriPricing Tuero")
st.subheader("Calculadora de precio de interés para Harina de Galleta en porcino")

st.write(
    "Sube una lonja de cereales de Barcelona en PDF. "
    "La app extraerá maíz, trigo forrajero, grasa 3º/5º y melaza."
)

uploaded_file = st.file_uploader(
    "Sube el PDF de la lonja",
    type=["pdf"],
)

if uploaded_file is None:
    st.info("Sube un PDF para empezar.")
    st.stop()

try:
    prices = extract_prices_from_pdf(uploaded_file)

    st.success("PDF leído correctamente. Precios extraídos.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Maíz", f"{prices['maiz']:.2f} €/t")
    col2.metric("Trigo forrajero", f"{prices['trigo_forrajero']:.2f} €/t")
    col3.metric("Grasa 3º/5º", f"{prices['grasa_3_5']:.2f} €/t")
    col4.metric("Melaza", f"{prices['melaza']:.2f} €/t")

    result = calcular_precio_interes(prices)

    st.divider()

    st.header("Resultado de pricing")

    c1, c2, c3 = st.columns(3)

    c1.metric("Valor técnico", f"{result['valor_tecnico']:.2f} €/t")
    c2.metric("Precio de interés", f"{result['precio_interes']:.2f} €/t")
    c3.metric(
        "Rango comercial",
        f"{result['precio_min']:.2f} - {result['precio_max']:.2f} €/t",
    )

    st.divider()

    st.header("Detalle del cálculo")

    df = pd.DataFrame(
        [
            ["Valor energético vs maíz", result["valor_energia_maiz"]],
            ["Valor energético vs trigo", result["valor_energia_trigo"]],
            ["Valor energético base medio", result["valor_energia_base"]],
            ["Valor bruto grasa incluida", result["valor_grasa_total"]],
            ["Valor bruto azúcares vs melaza", result["valor_melaza_total"]],
            ["Bonus grasa aplicado", result["bonus_grasa"]],
            ["Bonus melaza aplicado", result["bonus_melaza"]],
            ["Valor técnico", result["valor_tecnico"]],
            ["Precio de interés", result["precio_interes"]],
            ["Precio mínimo recomendado", result["precio_min"]],
            ["Precio máximo recomendado", result["precio_max"]],
        ],
        columns=["Concepto", "€/t"],
    )

    st.dataframe(df, use_container_width=True)

    st.divider()

    st.header("Argumento comercial")

    argumento = crear_argumento(prices, result)
    st.write(argumento)

except Exception as e:
    st.error("No se ha podido procesar el PDF.")
    st.warning(str(e))
    st.write(
        "Comprueba que el PDF sea de la Llotja de Cereals de Barcelona "
        "y que contenga maíz, trigo forrajero, grasa 3º/5º y melaza."
    )