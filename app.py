import streamlit as st
import pandas as pd

from extractor import extract_prices_from_pdf


# =========================
# Productos Tuero
# =========================

PRODUCTOS = {
    "España - Harina de Galleta Tuero": {
        "proteina": 10.7,
        "grasa": 8.0,
        "almidon": 48.0,
        "azucares": 12.5,
        "fibra": 1.0,
        "humedad": 9.0,
        "cenizas": 2.0,
        "ed_porcino": 3720,
    },
    "Portugal - Farinha de Bolacha Tuero": {
        "proteina": 10.7,
        "grasa": 10.5,
        "almidon": 48.0,
        "azucares": 12.5,
        "fibra": 1.0,
        "humedad": 9.0,
        "cenizas": 2.0,
        "ed_porcino": 3720,
    },
}

REFERENCIAS = {
    "ed_maiz": 3465,
    "ed_trigo": 3350,
}


# =========================
# Cálculo
# =========================

def calcular_precio_interes(prices: dict, producto: dict) -> dict:
    maiz = prices["maiz"]
    trigo = prices["trigo_forrajero"]
    grasa_ref = prices["grasa_3_5"]
    melaza = prices["melaza"]

    ed_producto = producto["ed_porcino"]
    grasa_pct = producto["grasa"] / 100
    azucares_pct = producto["azucares"] / 100

    valor_energia_maiz = maiz * ed_producto / REFERENCIAS["ed_maiz"]
    valor_energia_trigo = trigo * ed_producto / REFERENCIAS["ed_trigo"]
    valor_energia_base = (valor_energia_maiz + valor_energia_trigo) / 2

    valor_grasa_total = grasa_pct * grasa_ref
    valor_melaza_total = azucares_pct * melaza

    # Evitamos doble contabilización energética.
    bonus_grasa = valor_grasa_total * 0.30
    bonus_melaza = valor_melaza_total * 0.15

    valor_tecnico = valor_energia_base + bonus_grasa + bonus_melaza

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


def crear_argumento(nombre_producto: str, prices: dict, producto: dict, result: dict) -> str:
    return (
        f"Para {nombre_producto}, con maíz a {prices['maiz']:.2f} €/t, "
        f"trigo forrajero a {prices['trigo_forrajero']:.2f} €/t, "
        f"grasa 3º/5º a {prices['grasa_3_5']:.2f} €/t y melaza a "
        f"{prices['melaza']:.2f} €/t, el valor técnico estimado es "
        f"{result['valor_tecnico']:.2f} €/t. El precio de interés para porcino "
        f"se sitúa alrededor de {result['precio_interes']:.2f} €/t, con un rango "
        f"defendible entre {result['precio_min']:.2f} y {result['precio_max']:.2f} €/t. "
        f"Este producto debe defenderse como ingrediente energético de alta "
        f"palatabilidad, no solo como sustituto de cereal, porque combina "
        f"{producto['ed_porcino']:.0f} kcal ED porcino, {producto['grasa']:.1f}% grasa "
        f"y {producto['azucares']:.1f}% azúcares."
    )


def tabla_detalle(result: dict) -> pd.DataFrame:
    return pd.DataFrame(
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


# =========================
# Interfaz Streamlit
# =========================

st.set_page_config(
    page_title="NutriPricing Tuero",
    page_icon="🌾",
    layout="wide",
)

st.title("NutriPricing Tuero")
st.subheader("Calculadora de precio de interés para harinas Tuero en porcino")

st.write(
    "Sube una lonja de cereales de Barcelona en PDF. "
    "La app extraerá maíz, trigo forrajero, grasa 3º/5º y melaza."
)

uploaded_file = st.file_uploader(
    "Sube el PDF de la lonja",
    type=["pdf"],
)

st.sidebar.header("Configuración del producto")

producto_nombre = st.sidebar.selectbox(
    "Elige producto",
    list(PRODUCTOS.keys()),
)

modo_simulador = st.sidebar.checkbox(
    "Activar modo simulador",
    value=False,
)

producto_base = PRODUCTOS[producto_nombre].copy()

if modo_simulador:
    st.sidebar.subheader("Simulación nutricional")

    producto_base["ed_porcino"] = st.sidebar.number_input(
        "ED porcino kcal/kg",
        min_value=2500,
        max_value=5000,
        value=int(producto_base["ed_porcino"]),
        step=10,
    )

    producto_base["grasa"] = st.sidebar.number_input(
        "Grasa %",
        min_value=0.0,
        max_value=25.0,
        value=float(producto_base["grasa"]),
        step=0.1,
    )

    producto_base["azucares"] = st.sidebar.number_input(
        "Azúcares %",
        min_value=0.0,
        max_value=40.0,
        value=float(producto_base["azucares"]),
        step=0.1,
    )

    producto_base["proteina"] = st.sidebar.number_input(
        "Proteína %",
        min_value=0.0,
        max_value=30.0,
        value=float(producto_base["proteina"]),
        step=0.1,
    )

    producto_base["humedad"] = st.sidebar.number_input(
        "Humedad %",
        min_value=0.0,
        max_value=25.0,
        value=float(producto_base["humedad"]),
        step=0.1,
    )

st.sidebar.subheader("Matriz usada")

st.sidebar.write(f"ED porcino: {producto_base['ed_porcino']} kcal/kg")
st.sidebar.write(f"Proteína: {producto_base['proteina']} %")
st.sidebar.write(f"Grasa: {producto_base['grasa']} %")
st.sidebar.write(f"Almidón: {producto_base['almidon']} %")
st.sidebar.write(f"Azúcares: {producto_base['azucares']} %")
st.sidebar.write(f"Humedad: {producto_base['humedad']} %")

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

    st.divider()

    st.header("Producto seleccionado")
    st.write(producto_nombre)

    producto_df = pd.DataFrame(
        [
            ["ED porcino kcal/kg", producto_base["ed_porcino"]],
            ["Proteína %", producto_base["proteina"]],
            ["Grasa %", producto_base["grasa"]],
            ["Almidón %", producto_base["almidon"]],
            ["Azúcares %", producto_base["azucares"]],
            ["Fibra %", producto_base["fibra"]],
            ["Humedad %", producto_base["humedad"]],
            ["Cenizas %", producto_base["cenizas"]],
        ],
        columns=["Parámetro", "Valor"],
    )

    st.dataframe(producto_df, use_container_width=True)

    result = calcular_precio_interes(prices, producto_base)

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
    st.dataframe(tabla_detalle(result), use_container_width=True)

    st.divider()

    st.header("Comparativa España vs Portugal")

    comparativa = []

    for nombre, matriz in PRODUCTOS.items():
        r = calcular_precio_interes(prices, matriz)
        comparativa.append(
            {
                "Producto": nombre,
                "Grasa %": matriz["grasa"],
                "Azúcares %": matriz["azucares"],
                "ED porcino": matriz["ed_porcino"],
                "Valor técnico €/t": r["valor_tecnico"],
                "Precio interés €/t": r["precio_interes"],
                "Rango mínimo €/t": r["precio_min"],
                "Rango máximo €/t": r["precio_max"],
            }
        )

    comparativa_df = pd.DataFrame(comparativa)
    st.dataframe(comparativa_df, use_container_width=True)

    precio_espana = comparativa_df.loc[
        comparativa_df["Producto"] == "España - Harina de Galleta Tuero",
        "Precio interés €/t",
    ].iloc[0]

    precio_portugal = comparativa_df.loc[
        comparativa_df["Producto"] == "Portugal - Farinha de Bolacha Tuero",
        "Precio interés €/t",
    ].iloc[0]

    diferencia = round(precio_portugal - precio_espana, 2)

    st.info(
        f"Diferencia Portugal vs España: {diferencia:.2f} €/t "
        f"a favor de Portugal si el valor es positivo."
    )

    st.divider()

    st.header("Argumento comercial")
    st.write(crear_argumento(producto_nombre, prices, producto_base, result))

except Exception as e:
    st.error("No se ha podido procesar el PDF.")
    st.warning(str(e))
    st.write(
        "Comprueba que el PDF sea de la Llotja de Cereals de Barcelona "
        "y que contenga maíz, trigo forrajero, grasa 3º/5º y melaza."
    )