import numpy as np
import pandas as pd

import streamlit as st
import plotly.graph_objects as go

from components.styles import (
    COLORS,
    page_header,
    section_header,
    kpi_card,
    status_box,
    style_chart,
    format_number,
    format_percentage,
    format_millions
)

from components.data_loader import (
    load_monitoring_summary,
    load_monitoring_predictions,
    load_monitoring_table,
    filter_sales,
    calculate_prediction_metrics,
    dataframe_to_csv
)


# ==================================================
# 1. FILTROS DEL DASHBOARD
# ==================================================

def render_filters(datos):

    fecha_min = datos["date"].min().date()

    fecha_max = datos["date"].max().date()

    sucursales = sorted(
        datos["store_nbr"].unique().tolist()
    )

    familias = sorted(
        datos["family"].unique().tolist()
    )

    with st.container(border=True):

        col1, col2, col3 = st.columns(
            [1.4, 1, 1.4]
        )

        with col1:

            fechas = st.date_input(
                "Periodo de monitoreo",
                value=(fecha_min, fecha_max),
                min_value=fecha_min,
                max_value=fecha_max,
                format="DD/MM/YYYY",
                key="exec_fechas"
            )

        with col2:

            stores = st.multiselect(
                "Sucursal",
                options=sucursales,
                placeholder="Todas las sucursales",
                key="exec_stores"
            )

        with col3:

            families = st.multiselect(
                "Familia",
                options=familias,
                placeholder="Todas las familias",
                key="exec_families"
            )

    if len(fechas) != 2:

        st.info(
            "Selecciona una fecha inicial y final."
        )

        st.stop()

    filtrado = filter_sales(
        datos,
        start_date=fechas[0],
        end_date=fechas[1],
        stores=stores if stores else None,
        families=families if families else None
    )

    return filtrado


# ==================================================
# 2. INDICADORES PRINCIPALES
# ==================================================

def render_kpis(
    metricas,
    resumen,
    api_status,
    replicas_ready
):

    wape = metricas["wape"]

    referencia = resumen["wape_reference"]

    variacion = (
        (wape / referencia - 1) * 100
        if referencia > 0
        else np.nan
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        kpi_card(
            label="WAPE",
            value=format_percentage(wape),
            icon="target",
            accent=True,
            delta=(
                f"{format_percentage(variacion)} "
                "vs. referencia global"
            ),
            delta_type=(
                "success"
                if variacion <= 0
                else "danger"
            )
        )

    with col2:

        kpi_card(
            label="R²",
            value=format_number(
                metricas["r2"], 4
            ),
            detail="Desempeño del modelo",
            icon="sales"
        )

    with col3:

        kpi_card(
            label="Alertas integradas",
            value=format_number(
                resumen["total_alerts"]
            ),
            detail="Total del monitoreo",
            icon="bell",
            accent=True
        )

    with col4:

        kpi_card(
            label="Réplicas disponibles",
            value=(
                format_number(replicas_ready)
                if replicas_ready is not None
                else "N/D"
            ),
            detail=(
                "API operativa"
                if api_status["available"]
                else "API no disponible"
            ),
            icon="layers"
        )


# ==================================================
# 3. VENTAS REALES VS PREDICHAS
# ==================================================

def render_sales_trend(datos):

    diario = (
        datos.groupby(
            "date",
            as_index=False
        )
        .agg(
            Real=("sales", "sum"),
            Prediccion=(
                "predicted_sales",
                "sum"
            )
        )
        .sort_values("date")
    )

    with st.container(border=True):

        section_header(
            "Ventas reales vs. predichas",
            "Evolución del volumen diario",
            icon="forecast"
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=diario["date"],
                y=diario["Real"],
                name="Ventas reales",
                mode="lines+markers",
                line=dict(
                    color=COLORS["primary"],
                    width=2.8
                ),
                marker=dict(size=4),
                fill="tozeroy",
                fillcolor="rgba(0,87,217,0.06)",
                hovertemplate=(
                    "Real: %{y:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        fig.add_trace(
            go.Scatter(
                x=diario["date"],
                y=diario["Prediccion"],
                name="Ventas predichas",
                mode="lines",
                line=dict(
                    color=COLORS["steel"],
                    width=2.4,
                    dash="dash"
                ),
                hovertemplate=(
                    "Predicción: %{y:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(fig, height=290)

        fig.update_layout(
            hovermode="x unified"
        )

        fig.update_xaxes(
            tickformat="%d/%m",
            hoverformat="%d/%m/%Y"
        )

        fig.update_yaxes(
            title_text="Volumen de ventas",
            rangemode="tozero"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ==================================================
# 4. DESEMPEÑO PREDICTIVO
# ==================================================

def render_performance(metricas, resumen):

    referencia = resumen["wape_reference"]

    actual = metricas["wape"]

    with st.container(border=True):

        section_header(
            "Desempeño predictivo",
            "Comparación del WAPE",
            icon="target"
        )

        st.caption("Referencia global · Prueba final")

        st.markdown(
            f"**{format_percentage(referencia)}**"
        )

        maximo = max(
            referencia,
            actual if np.isfinite(actual) else 0,
            1
        ) * 1.25

        st.progress(
            float(referencia / maximo)
        )

        st.caption("Monitoreo · Selección actual")

        st.markdown(
            f"**{format_percentage(actual)}**"
        )

        st.progress(
            float(actual / maximo)
            if np.isfinite(actual)
            else 0.0
        )

        status_box(
            message=(
                "Estado global: "
                + resumen["predictive_status"]
            ),
            status=resumen["predictive_status"]
        )

        st.caption(
            "El estado global corresponde "
            "a la ejecución completa de monitoreo."
        )


# ==================================================
# 5. VENTAS POR FAMILIA
# ==================================================

def render_family_sales(datos):

    familias = (
        datos.groupby(
            "family",
            as_index=False
        )["sales"]
        .sum()
        .sort_values("sales")
    )

    with st.container(border=True):

        section_header(
            "Ventas por familia",
            "Participación por volumen",
            icon="layers"
        )

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=familias["sales"],
                y=familias["family"],
                orientation="h",
                marker_color=[
                    COLORS["primary"]
                    if i == len(familias) - 1
                    else COLORS["steel"]
                    for i in range(len(familias))
                ],
                text=[
                    format_millions(v)
                    for v in familias["sales"]
                ],
                textposition="auto",
                hovertemplate=(
                    "%{y}: %{x:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=280,
            showlegend=False
        )

        fig.update_xaxes(
            showgrid=True,
            gridcolor="#E8EDF3",
            rangemode="tozero"
        )

        fig.update_yaxes(
            showgrid=False,
            automargin=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ==================================================
# 6. COMPARACION POR SUCURSAL
# ==================================================

def render_store_sales(datos):

    sucursales = (
        datos.groupby(
            "store_nbr",
            as_index=False
        )
        .agg(
            Real=("sales", "sum"),
            Prediccion=(
                "predicted_sales",
                "sum"
            )
        )
        .sort_values(
            "Real",
            ascending=False
        )
    )

    sucursales["Sucursal"] = (
        sucursales["store_nbr"]
        .astype(str)
    )

    with st.container(border=True):

        section_header(
            "Comparativo por sucursal",
            "Volumen real vs. predicho",
            icon="store"
        )

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=sucursales["Sucursal"],
                y=sucursales["Real"],
                name="Real",
                marker_color=COLORS["primary"]
            )
        )

        fig.add_trace(
            go.Bar(
                x=sucursales["Sucursal"],
                y=sucursales["Prediccion"],
                name="Predicción",
                marker_color=COLORS["steel_light"]
            )
        )

        style_chart(fig, height=280)

        fig.update_layout(
            barmode="group",
            bargap=0.25
        )

        fig.update_xaxes(
            type="category",
            title_text="Sucursal"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ==================================================
# 7. MONITOREO Y ALERTAS
# ==================================================

def render_alert_summary(resumen):

    with st.container(border=True):

        section_header(
            "Monitoreo y alertas",
            "Resumen de riesgos operativos",
            icon="bell"
        )

        st.markdown(
            f"### {resumen['max_consecutive_critical_days']}"
        )

        st.caption(
            "Máximo de días críticos consecutivos"
        )

        st.divider()

        st.markdown(
            f"### {resumen['critical_commercial_drift']}"
        )

        st.caption(
            "Predictores con drift comercial crítico"
        )

        st.divider()

        st.markdown(
            f"**Modelo Champion V"
            f"{resumen['model_version']}**"
        )

        st.caption("Random Forest A")

        decision = resumen["Decision"]

        status = {

            "MANTENER MODELO": "NORMAL",

            "INTENSIFICAR MONITOREO":
                "ADVERTENCIA",

            "EVALUAR REENTRENAMIENTO":
                "CRITICO",

            "VALIDAR DATOS":
                "CRITICO"

        }.get(decision, "NO EVALUABLE")

        status_box(
            decision,
            status=status
        )


# ==================================================
# 8. RESUMEN COMERCIAL
# ==================================================

def render_commercial_summary(metricas):

    with st.container(border=True):

        section_header(
            "Indicadores comerciales",
            "Resultados de la selección actual",
            icon="sales"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Ventas reales",
            format_millions(
                metricas["ventas_reales"]
            )
        )

        col2.metric(
            "Ventas predichas",
            format_millions(
                metricas["ventas_predichas"]
            )
        )

        col3.metric(
            "Cumplimiento",
            format_percentage(
                metricas["cumplimiento_pct"]
            )
        )

        col4.metric(
            "Sesgo predictivo",
            format_percentage(
                metricas["sesgo_pct"]
            )
        )


# ==================================================
# 9. PAGINA PRINCIPAL
# ==================================================

def render(
    api_status,
    replicas_ready=None
):

    page_header(
        "Resumen ejecutivo",
        "Monitoreo del modelo y desempeño comercial",
        icon="home"
    )

    resumen = load_monitoring_summary()

    datos = load_monitoring_predictions()

    st.caption(
        "Periodo histórico de monitoreo: "
        f"{resumen['monitoring_start']} al "
        f"{resumen['monitoring_end']}"
    )

    datos = render_filters(datos)

    if datos.empty:

        st.warning(
            "No existen registros para los "
            "filtros seleccionados."
        )

        return

    metricas = calculate_prediction_metrics(
        datos
    )

    render_kpis(
        metricas,
        resumen,
        api_status,
        replicas_ready
    )

    col1, col2 = st.columns([1.9, 1])

    with col1:

        render_sales_trend(datos)

    with col2:

        render_performance(
            metricas,
            resumen
        )

    col3, col4, col5 = st.columns(
        [1, 1.15, 0.95]
    )

    with col3:

        render_family_sales(datos)

    with col4:

        render_store_sales(datos)

    with col5:

        render_alert_summary(resumen)

    render_commercial_summary(metricas)

    with st.expander(
        "Consultar y exportar datos"
    ):

        st.dataframe(
            datos[
                [
                    "date",
                    "store_nbr",
                    "family",
                    "sales",
                    "predicted_sales"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Descargar datos en CSV",
            data=dataframe_to_csv(datos),
            file_name="resumen_ejecutivo.csv",
            mime="text/csv"
        )