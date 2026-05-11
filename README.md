# NutriPricing Tuero

Agente IA comercial-nutricional para calcular el precio de interés de Harina de Galleta Tuero en porcino.

## Qué hace

- Lee una lonja en PDF de Llotja de Cereals de Barcelona.
- Extrae maíz, trigo forrajero, melaza y grasa 3º/5º.
- Calcula:
  - valor energético equivalente,
  - valor bruto de grasa,
  - valor bruto de azúcares contra melaza,
  - valor técnico,
  - precio de interés cliente,
  - rango comercial defendible.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Uso con interfaz web

```bash
streamlit run app.py
```

## Uso por terminal

Con PDF:

```bash
python cli.py --pdf "Preus 19_2026.pdf"
```

Con precios manuales:

```bash
python cli.py --manual --maiz 240 --trigo 234 --melaza 265 --grasa 1080
```

## Hipótesis de cálculo

El agente usa el valor energético ED porcino de la ficha técnica de Harina de Galleta Tuero y lo compara contra maíz y trigo. Después incorpora parcialmente el valor de la grasa y de los azúcares para evitar doble contabilización energética.

Matriz Harina de Galleta Tuero usada:

- Proteína bruta: 10,7%
- Grasa bruta: 8,0%
- Almidón: 48,0%
- Azúcares: 12,5%
- Fibra bruta: 1,0%
- Humedad: 9,0%
- ED porcino: 3720 kcal/kg

## Próximas mejoras

- Añadir parser específico para Mercolleida.
- Añadir parser específico para Castilla y León.
- Guardar históricos en base de datos.
- Añadir alertas de precio por email/WhatsApp.
- Conectar a CRM.
