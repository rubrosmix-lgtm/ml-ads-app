import streamlit as st
import pandas as pd

st.title("ML Ads Analyzer Pro")

st.write("Subí el CSV exportado de Mercado Libre Ads")

# Parámetros del negocio
st.sidebar.header("Parámetros")

objetivo_acos = st.sidebar.slider("ACOS objetivo (%)", 3, 20, 8)
stock_total = st.sidebar.number_input("Stock total disponible", value=3000)
ventas_dia = st.sidebar.number_input("Ventas promedio por día", value=50)

archivo = st.file_uploader("Subir CSV de campañas", type=["csv"])

if archivo:
    df = pd.read_csv(archivo)

    st.subheader("Datos cargados")
    st.dataframe(df.head())

    # Detectar columnas típicas
    columnas = df.columns.str.lower()

    # Intentar mapear automáticamente
    gasto_col = None
    ventas_col = None
    campaña_col = None

    for col in df.columns:
        c = col.lower()
        if "gasto" in c or "cost" in c:
            gasto_col = col
        if "venta" in c or "revenue" in c:
            ventas_col = col
        if "camp" in c or "name" in c:
            campaña_col = col

    if gasto_col and ventas_col:
        df["ACOS"] = (df[gasto_col] / df[ventas_col]) * 100

        def decision(acos):
            if acos > objetivo_acos + 2:
                return "Bajar presupuesto"
            elif acos < objetivo_acos - 3:
                return "Escalar"
            else:
                return "Mantener"

        df["Acción"] = df["ACOS"].apply(decision)

        st.subheader("Resultado por campaña")
        columnas_mostrar = [campaña_col, gasto_col, ventas_col, "ACOS", "Acción"]
        columnas_mostrar = [c for c in columnas_mostrar if c]

        st.dataframe(df[columnas_mostrar])

        # Resumen
        st.subheader("Resumen estratégico")

        escalar = (df["Acción"] == "Escalar").sum()
        bajar = (df["Acción"] == "Bajar presupuesto").sum()

        st.write(f"Campañas para escalar: {escalar}")
        st.write(f"Campañas para bajar: {bajar}")

        # Recomendación de presupuesto
        presupuesto_actual = df[gasto_col].sum()

        if escalar > bajar:
            recomendacion = presupuesto_actual * 1.2
            st.success(f"Recomendación: subir presupuesto a ${recomendacion:,.0f}")
        elif bajar > escalar:
            recomendacion = presupuesto_actual * 0.8
            st.warning(f"Recomendación: bajar presupuesto a ${recomendacion:,.0f}")
        else:
            st.info("Mantener presupuesto actual")

        # Riesgo por stock
        if stock_total < ventas_dia * 10:
            st.error("Alerta: Stock bajo para escalar campañas")
        else:
            st.success("Stock suficiente para escalar")

    else:
        st.error("No se pudieron identificar columnas de gasto y ventas en el CSV")