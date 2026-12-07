import numpy as np
import pandas as pd

import streamlit as st
import plotly.graph_objects as go

from components.styles import (
    COLORS,
    STATUS_COLORS,
    page_header,
    section_header,
    kpi_card,
    status_box,
    style_chart,
    format_number,
    format_percentage
)

from components.data_loader import (
    load_monitoring_summary,
    load_monitoring_table,
    load_monitoring_policy,
    load_monitoring_predictions,
    calculate_prediction_metrics,
    load_metric,
    dataframe_to_csv
)


# ==================================================
# 1. CONFIGURACION
# ==================================================

FAMILIAS = {
    "GROCERY I": "Abarrotes",
    "BEVERAGES": "Bebidas",
    "PRODUCE": "Frutas y verduras",
    "CLEANING": "Limpieza",
    "DAIRY": "Lacteos",
    "BREAD/BAKERY": "Panaderia"
}

ESTADOS = [
    "NORMAL",
    "ADVERTENCIA",
    "CRITICO",
    "NO EVALUABLE"
]


# ==================================================
# 2. POLITICA DE MONITOREO
# ==================================================

def obtener_umbrales(politica, resumen):

    performance = politica["performance"]

    referencia = float(
        resumen["wape_reference"]
    )

    warning = float(
        performance["warning_relative_pct"]
    )

    critical = float(
        performance["critical_relative_pct"]
    )

    return {

        "referencia": referencia,

        "warning_pct": warning,

        "critical_pct": critical,

        "warning_wape":
            referencia * (1 + warning / 100),

        "critical_wape":
            referencia * (1 + critical / 100),

        "dias_criticos": int(
            performance["consecutive_critical_days"]
        ),

        "ventana": int(
            performance["rolling_window_days"]
        )
    }


def clasificar_degradacion(valor, umbrales):

    if not np.isfinite(valor):

        return "NO EVALUABLE"

    if valor >= umbrales["critical_pct"]:

        return "CRITICO"

    if valor >= umbrales["warning_pct"]:

        return "ADVERTENCIA"

    return "NORMAL"


# ==================================================
# 3. INDICADORES PRINCIPALES
# ==================================================

def render_kpis(metricas, resumen, umbrales):

    referencia = umbrales["referencia"]

    wape = metricas["wape"]

    variacion = (
        (wape / referencia - 1) * 100
        if referencia > 0
        else np.nan
    )

    estado = resumen["predictive_status"]

    tipo_delta = {

        "NORMAL": "success",

        "ADVERTENCIA": "warning",

        "CRITICO": "danger"

    }.get(estado, "neutral")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        kpi_card(
            label="WAPE referencia",
            value=format_percentage(referencia),
            detail="Conjunto de prueba final",
            icon="target"
        )

    with c2:

        kpi_card(
            label="WAPE monitoreo",
            value=format_percentage(wape),
            detail="Periodo completo de monitoreo",
            icon="drift",
            accent=True
        )

    with c3:

        kpi_card(
            label="Variacion relativa",
            value=format_percentage(variacion),
            icon="forecast",
            delta=(
                "Reduccion del error"
                if variacion < 0
                else "Variacion del error"
            ),
            delta_type=(
                "success"
                if variacion <= 0
                else "warning"
            )
        )

    with c4:

        kpi_card(
            label="Estado predictivo global",
            value=estado,
            icon="check",
            delta="Politica de monitoreo",
            delta_type=tipo_delta
        )


# ==================================================
# 4. METRICAS COMPLEMENTARIAS
# ==================================================

def render_additional_metrics(metricas):

    with st.container(border=True):

        section_header(
            "Indicadores de desempeno",
            "Metricas complementarias del monitoreo",
            icon="sales"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "MAE",
            format_number(metricas["mae"], 2)
        )

        c2.metric(
            "RMSE",
            format_number(metricas["rmse"], 2)
        )

        c3.metric(
            "R2",
            format_number(metricas["r2"], 4)
        )

        c4.metric(
            "Sesgo predictivo",
            format_percentage(
                metricas["sesgo_pct"]
            )
        )

        st.caption(
            "Un sesgo positivo indica "
            "sobreestimacion global del modelo. "
            "Un sesgo negativo indica subestimacion."
        )


# ==================================================
# 5. FILTRO TEMPORAL
# ==================================================

def render_date_filter(diario, resumen):

    inicio = pd.Timestamp(
        resumen["monitoring_start"]
    )

    fin = pd.Timestamp(
        resumen["monitoring_end"]
    )

    with st.container(border=True):

        c1, c2 = st.columns([1, 1.3])

        with c1:

            periodo = st.selectbox(
                "Periodo de visualizacion",
                options=[
                    "Monitoreo",
                    "Prueba final y monitoreo"
                ],
                key="concept_period"
            )

        if periodo == "Monitoreo":

            datos = diario[
                (diario["date"] >= inicio)
                &
                (diario["date"] <= fin)
            ].copy()

        else:

            datos = diario.copy()

        fecha_min = datos["date"].min().date()

        fecha_max = datos["date"].max().date()

        with c2:

            fechas = st.date_input(
                "Rango de fechas",
                value=(fecha_min, fecha_max),
                min_value=fecha_min,
                max_value=fecha_max,
                format="DD/MM/YYYY",
                key=f"concept_dates_{periodo}"
            )

    if len(fechas) != 2:

        st.info(
            "Selecciona una fecha inicial y final."
        )

        st.stop()

    return datos[
        (datos["date"] >= pd.Timestamp(fechas[0]))
        &
        (datos["date"] <= pd.Timestamp(fechas[1]))
    ].copy()


# ==================================================
# 6. EVOLUCION DEL ERROR PREDICTIVO
# ==================================================

def render_wape_evolution(
    diario,
    umbrales,
    resumen
):

    with st.container(border=True):

        section_header(
            "Evolucion del error predictivo",
            "WAPE diario y WAPE movil",
            icon="drift"
        )

        mostrar_diario = st.checkbox(
            "Mostrar WAPE diario",
            value=True,
            key="concept_show_daily"
        )

        fig = go.Figure()

        if mostrar_diario:

            fig.add_trace(

                go.Scatter(

                    x=diario["date"],

                    y=diario["WAPE_Diario"],

                    name="WAPE diario",

                    mode="lines",

                    line=dict(
                        color=COLORS["steel_light"],
                        width=1.5
                    ),

                    hovertemplate=(
                        "WAPE diario: %{y:.2f}%"
                        "<extra></extra>"
                    )
                )
            )

        fig.add_trace(

            go.Scatter(

                x=diario["date"],

                y=diario["WAPE_Movil_7D"],

                name=(
                    f"WAPE movil "
                    f"{umbrales['ventana']} dias"
                ),

                mode="lines+markers",

                line=dict(
                    color=COLORS["primary"],
                    width=3
                ),

                marker=dict(size=4),

                hovertemplate=(
                    "WAPE movil: %{y:.2f}%"
                    "<extra></extra>"
                )
            )
        )

        fig.add_hline(
            y=umbrales["referencia"],
            line_dash="dot",
            line_color=COLORS["steel"],
            annotation_text="Referencia"
        )

        fig.add_hline(
            y=umbrales["warning_wape"],
            line_dash="dash",
            line_color=COLORS["warning"],
            annotation_text="Advertencia"
        )

        fig.add_hline(
            y=umbrales["critical_wape"],
            line_dash="dash",
            line_color=COLORS["danger"],
            annotation_text="Critico"
        )

        inicio_monitoreo = pd.Timestamp(
            resumen["monitoring_start"]
        )

        if (
            diario["date"].min()
            < inicio_monitoreo
            <= diario["date"].max()
        ):

            fig.add_vline(
                x=inicio_monitoreo.timestamp()
                * 1000,
                line_dash="dot",
                line_color=COLORS["neutral"]
            )

        alertas = diario[
            diario["Estado_Predictivo"].isin(
                ["ADVERTENCIA", "CRITICO"]
            )
        ]

        for estado in [
            "ADVERTENCIA",
            "CRITICO"
        ]:

            puntos = alertas[
                alertas["Estado_Predictivo"]
                == estado
            ]

            if not puntos.empty:

                fig.add_trace(

                    go.Scatter(

                        x=puntos["date"],

                        y=puntos["WAPE_Movil_7D"],

                        mode="markers",

                        name=estado,

                        marker=dict(
                            size=10,
                            color=STATUS_COLORS[estado],
                            line=dict(
                                color="#FFFFFF",
                                width=1
                            )
                        )
                    )
                )

        style_chart(
            fig,
            height=340
        )

        fig.update_layout(
            hovermode="x unified"
        )

        fig.update_xaxes(
            tickformat="%d/%m",
            hoverformat="%d/%m/%Y"
        )

        fig.update_yaxes(
            title_text="WAPE (%)",
            ticksuffix="%",
            rangemode="tozero"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "El filtro modifica la visualizacion "
            "temporal. Los indicadores globales "
            "mantienen el periodo completo."
        )


# ==================================================
# 7. COMPARACION DE VENTAS
# ==================================================

def render_sales_comparison(diario):

    with st.container(border=True):

        section_header(
            "Ventas reales vs. predichas",
            "Comportamiento comercial del periodo",
            icon="sales"
        )

        fig = go.Figure()

        fig.add_trace(

            go.Scatter(

                x=diario["date"],

                y=diario["Ventas_Reales"],

                name="Ventas reales",

                mode="lines",

                line=dict(
                    color=COLORS["primary"],
                    width=2.5
                ),

                fill="tozeroy",

                fillcolor="rgba(0,87,217,0.06)"
            )
        )

        fig.add_trace(

            go.Scatter(

                x=diario["date"],

                y=diario["Ventas_Predichas"],

                name="Ventas predichas",

                mode="lines",

                line=dict(
                    color=COLORS["steel"],
                    width=2,
                    dash="dash"
                )
            )
        )

        style_chart(
            fig,
            height=290
        )

        fig.update_xaxes(
            tickformat="%d/%m",
            hoverformat="%d/%m/%Y"
        )

        fig.update_yaxes(
            title_text="Volumen de ventas",
            rangemode="tozero"
        )

        fig.update_layout(
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ==================================================
# 8. DESVIACION COMERCIAL DIARIA
# ==================================================

def render_daily_bias(diario):

    with st.container(border=True):

        section_header(
            "Desviacion comercial diaria",
            "Diferencia entre ventas reales y predichas",
            icon="target"
        )

        valores = diario[
            "Desviacion_Ventas_Pct"
        ]

        fig = go.Figure(

            go.Bar(

                x=diario["date"],

                y=valores,

                marker_color=[
                    COLORS["primary"]
                    if v >= 0
                    else COLORS["steel"]
                    for v in valores
                ],

                hovertemplate=(
                    "Desviacion: %{y:.2f}%"
                    "<extra></extra>"
                )
            )
        )

        fig.add_hline(
            y=0,
            line_color=COLORS["neutral"]
        )

        style_chart(
            fig,
            height=290,
            showlegend=False
        )

        fig.update_xaxes(
            tickformat="%d/%m"
        )

        fig.update_yaxes(
            ticksuffix="%"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "Desviacion comercial = "
            "(Real - Prediccion) / Prediccion."
        )


# ==================================================
# 9. MAPA DE CALOR POR SERIE COMERCIAL
# ==================================================

def render_heatmap(series, umbrales):

    with st.container(border=True):

        section_header(
            "Mapa de calor de degradacion predictiva",
            "Analisis por sucursal y familia",
            icon="layers"
        )

        datos = series.copy()

        datos["Familia"] = datos["family"].map(
            FAMILIAS
        ).fillna(datos["family"])

        matriz = datos.pivot_table(
            index="store_nbr",
            columns="Familia",
            values="Degradacion_WAPE_Pct",
            aggfunc="first"
        )

        matriz = matriz.sort_index()

        valores = matriz.to_numpy(
            dtype=float
        )

        # Clasificacion visual de las celdas.
        # Se conservan los valores reales en el texto.

        niveles = np.full(
            valores.shape,
            np.nan
        )

        validos = np.isfinite(valores)

        niveles[validos] = 0

        niveles[
            validos
            &
            (valores >= umbrales["warning_pct"])
        ] = 1

        niveles[
            validos
            &
            (valores >= umbrales["critical_pct"])
        ] = 2

        textos = np.array([

            [
                format_percentage(v, 1)
                if np.isfinite(v)
                else ""
                for v in fila
            ]

            for fila in valores
        ])

        fig = go.Figure(

            go.Heatmap(

                z=niveles,

                x=matriz.columns.tolist(),

                y=[
                    f"Sucursal {s}"
                    for s in matriz.index
                ],

                customdata=valores,

                text=textos,

                texttemplate="%{text}",

                textfont=dict(
                    size=12,
                    color="#101828"
                ),

                colorscale=[
                    [0.0, "#CBEBD8"],
                    [0.2499, "#CBEBD8"],
                    [0.25, "#FDE7BA"],
                    [0.7499, "#FDE7BA"],
                    [0.75, "#F6B9B9"],
                    [1.0, "#F6B9B9"]
                ],

                zmin=0,

                zmax=2,

                xgap=4,

                ygap=4,

                colorbar=dict(
                    tickvals=[0, 1, 2],
                    ticktext=[
                        "Normal",
                        "Advertencia",
                        "Critico"
                    ],
                    thickness=12
                ),

                hoverongaps=False,

                hovertemplate=(
                    "%{y}<br>"
                    "Familia: %{x}<br>"
                    "Degradacion: %{customdata:.2f}%"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=420,
            showlegend=False
        )

        fig.update_xaxes(
            side="top",
            tickangle=0
        )

        fig.update_yaxes(
            autorange="reversed",
            showgrid=False,
            automargin=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "Los valores negativos representan "
            "una reduccion relativa del error. "
            "Los positivos representan deterioro."
        )


# ==================================================
# 10. DESEMPENO POR SEGMENTO
# ==================================================

def render_segment_performance(
    sucursales,
    familias
):

    with st.container(border=True):

        section_header(
            "Desempeno por segmento comercial",
            "Comparacion de WAPE por sucursal o familia",
            icon="store"
        )

        nivel = st.radio(
            "Nivel de analisis",
            options=["Sucursal", "Familia"],
            horizontal=True,
            key="concept_segment"
        )

        if nivel == "Sucursal":

            tabla = sucursales.copy()

            tabla["Segmento"] = (
                "Sucursal "
                + tabla["store_nbr"].astype(str)
            )

        else:

            tabla = familias.copy()

            tabla["Segmento"] = (
                tabla["family"]
                .map(FAMILIAS)
                .fillna(tabla["family"])
            )

        tabla = tabla.sort_values(
            "WAPE_Monitoreo",
            ascending=True
        )

        fig = go.Figure()

        fig.add_trace(

            go.Bar(

                x=tabla["WAPE_Referencia"],

                y=tabla["Segmento"],

                name="Referencia",

                orientation="h",

                marker_color=COLORS["steel_light"]
            )
        )

        fig.add_trace(

            go.Bar(

                x=tabla["WAPE_Monitoreo"],

                y=tabla["Segmento"],

                name="Monitoreo",

                orientation="h",

                marker_color=COLORS["primary"]
            )
        )

        style_chart(
            fig,
            height=350
        )

        fig.update_layout(
            barmode="group"
        )

        fig.update_xaxes(
            title_text="WAPE (%)",
            ticksuffix="%"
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
# 11. PERSISTENCIA TEMPORAL
# ==================================================

def render_persistence(
    diario,
    persistencia,
    resumen,
    umbrales
):

    with st.container(border=True):

        section_header(
            "Persistencia de alertas predictivas",
            "Seguimiento de dias criticos consecutivos",
            icon="calendar"
        )

        inicio = pd.Timestamp(
            resumen["monitoring_start"]
        )

        fin = pd.Timestamp(
            resumen["monitoring_end"]
        )

        monitoreo = diario[
            (diario["date"] >= inicio)
            &
            (diario["date"] <= fin)
        ].copy()

        criticos = int(
            (
                monitoreo["Estado_Predictivo"]
                == "CRITICO"
            ).sum()
        )

        advertencias = int(
            (
                monitoreo["Estado_Predictivo"]
                == "ADVERTENCIA"
            ).sum()
        )

        max_consecutivos = int(
            resumen["max_consecutive_critical_days"]
        )

        limite = umbrales["dias_criticos"]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Dias criticos",
            criticos
        )

        c2.metric(
            "Dias en advertencia",
            advertencias
        )

        c3.metric(
            "Maximo consecutivo",
            max_consecutivos
        )

        c4.metric(
            "Umbral de persistencia",
            f"{limite} dias"
        )

        st.progress(
            min(
                max_consecutivos / max(limite, 1),
                1.0
            )
        )

        if max_consecutivos >= limite:

            status_box(
                "Se alcanzo el umbral "
                "de persistencia critica.",
                "CRITICO"
            )

        else:

            status_box(
                f"Persistencia observada: "
                f"{max_consecutivos} de "
                f"{limite} dias consecutivos.",
                (
                    "ADVERTENCIA"
                    if max_consecutivos > 0
                    else "NORMAL"
                )
            )

        with st.expander(
            "Consultar persistencia temporal"
        ):

            st.dataframe(
                persistencia,
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                "Descargar persistencia temporal",
                data=dataframe_to_csv(persistencia),
                file_name="persistencia_temporal.csv",
                mime="text/csv",
                icon=":material/download:"
            )

        st.caption(
            "La persistencia se calcula sobre "
            "todo el periodo de monitoreo."
        )


# ==================================================
# 12. SIMULACIONES DE CONCEPT DRIFT
# ==================================================

def render_simulations(umbrales):

    with st.container(border=True):

        section_header(
            "Simulacion de deterioro predictivo",
            "Escenarios controlados del notebook",
            icon="target"
        )

        try:

            tabla = load_metric(
                "59_concept_drift_simulado.csv"
            )

        except FileNotFoundError:

            st.warning(
                "No se encontro el archivo "
                "de simulaciones."
            )

            return

        columnas = {

            str(c).strip().lower(): c

            for c in tabla.columns
        }

        col_escenario = columnas.get(
            "escenario"
        )

        col_wape = next(

            (

                columnas[nombre]

                for nombre in [
                    "wape",
                    "wape_actual",
                    "wape_simulado",
                    "wape_monitoreo"
                ]

                if nombre in columnas
            ),

            None
        )

        if (
            col_escenario is not None
            and col_wape is not None
        ):

            datos = tabla.copy()

            datos[col_wape] = pd.to_numeric(
                datos[col_wape],
                errors="coerce"
            )

            datos = datos.dropna(
                subset=[col_wape]
            )

            datos["Degradacion_Relativa"] = (
                datos[col_wape]
                / umbrales["referencia"]
                - 1
            ) * 100

            estados = datos[
                "Degradacion_Relativa"
            ].apply(
                lambda v:
                    clasificar_degradacion(
                        v,
                        umbrales
                    )
            )

            fig = go.Figure(

                go.Bar(

                    x=datos[col_escenario],

                    y=datos[col_wape],

                    marker_color=[
                        STATUS_COLORS.get(
                            estado,
                            COLORS["neutral"]
                        )
                        for estado in estados
                    ],

                    text=[
                        format_percentage(v)
                        for v in datos[col_wape]
                    ],

                    textposition="outside",

                    cliponaxis=False
                )
            )

            fig.add_hline(
                y=umbrales["warning_wape"],
                line_dash="dash",
                line_color=COLORS["warning"],
                annotation_text="Advertencia"
            )

            fig.add_hline(
                y=umbrales["critical_wape"],
                line_dash="dash",
                line_color=COLORS["danger"],
                annotation_text="Critico"
            )

            style_chart(
                fig,
                height=310,
                showlegend=False
            )

            fig.update_yaxes(
                title_text="WAPE (%)",
                ticksuffix="%",
                rangemode="tozero"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:

            st.caption(
                "El archivo utiliza una estructura "
                "distinta para los indicadores. "
                "Se muestran los resultados originales."
            )

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Descargar simulaciones",
            data=dataframe_to_csv(tabla),
            file_name="concept_drift_simulado.csv",
            mime="text/csv",
            icon=":material/download:"
        )

        st.info(
            "Los escenarios son sinteticos y fueron "
            "generados para validar la politica "
            "de deteccion de deterioro predictivo."
        )


# ==================================================
# 13. DECISION OPERATIVA
# ==================================================

def render_operational_decision(resumen):

    with st.container(border=True):

        section_header(
            "Politica de reentrenamiento",
            "Decision integrada del sistema MLOps",
            icon="layers"
        )

        decision = resumen["Decision"]

        estado = {

            "MANTENER MODELO": "NORMAL",

            "INTENSIFICAR MONITOREO":
                "ADVERTENCIA",

            "EVALUAR REENTRENAMIENTO":
                "CRITICO",

            "VALIDAR DATOS":
                "CRITICO"

        }.get(
            decision,
            "NO EVALUABLE"
        )

        status_box(
            decision,
            estado
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Estado predictivo",
            resumen["predictive_status"]
        )

        c2.metric(
            "Drift comercial critico",
            resumen["critical_commercial_drift"]
        )

        c3.metric(
            "Alertas integradas",
            resumen["total_alerts"]
        )

        st.markdown(
            "**Motivo de la decision:**"
        )

        st.write(
            resumen.get(
                "Motivo",
                "Consultar evidencia de monitoreo."
            )
        )

        st.markdown(
            "**Reentrenamiento automatico:** "
            + (
                "Si"
                if resumen.get("Reentrenar") is True
                else "No"
            )
        )

        st.caption(
            "La decision de reentrenamiento "
            "requiere revision y aprobacion, "
            "ademas de una evaluacion independiente."
        )


# ==================================================
# 14. DETALLE DE ALERTAS TEMPORALES
# ==================================================

def render_temporal_alerts(alertas):

    with st.container(border=True):

        section_header(
            "Detalle de alertas temporales",
            "Eventos identificados durante el monitoreo",
            icon="bell"
        )

        if alertas.empty:

            st.success(
                "No se identificaron alertas temporales."
            )

            return

        st.dataframe(
            alertas,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Descargar alertas temporales",
            data=dataframe_to_csv(alertas),
            file_name="alertas_temporales.csv",
            mime="text/csv",
            icon=":material/download:"
        )


# ==================================================
# 15. METODOLOGIA
# ==================================================

def render_methodology():

    with st.expander(
        "Consultar metodologia predictiva"
    ):

        st.markdown(
            """
            **WAPE**

            Error absoluto ponderado sobre
            el volumen real de ventas.

            **MAE**

            Error absoluto medio.

            **RMSE**

            Raiz del error cuadratico medio,
            sensible a errores de mayor magnitud.

            **R2**

            Proporcion de variabilidad explicada
            respecto a la referencia de la media.

            **WAPE movil**

            Cociente entre la suma movil de errores
            absolutos y la suma movil de ventas reales.

            **Degradacion relativa**

            Variacion porcentual del WAPE de
            monitoreo respecto al WAPE de referencia.

            **Persistencia**

            Seguimiento de dias consecutivos
            que superan el umbral critico.

            El deterioro predictivo constituye
            una senal de posible Concept Drift,
            pero no demuestra por si solo
            un cambio en la relacion entre
            predictores y variable objetivo.
            """
        )


# ==================================================
# 16. PAGINA PRINCIPAL
# ==================================================

def render():

    page_header(
        "Concept Drift",
        "Monitoreo del desempeno predictivo",
        icon="forecast"
    )

    resumen = load_monitoring_summary()

    politica = load_monitoring_policy()

    umbrales = obtener_umbrales(
        politica,
        resumen
    )

    predicciones = load_monitoring_predictions()

    inicio = pd.Timestamp(
        resumen["monitoring_start"]
    )

    fin = pd.Timestamp(
        resumen["monitoring_end"]
    )

    predicciones = predicciones[
        (predicciones["date"] >= inicio)
        &
        (predicciones["date"] <= fin)
    ].copy()

    metricas = calculate_prediction_metrics(
        predicciones
    )

    diario = load_monitoring_table(
        "monitoreo_diario.csv"
    )

    diario["date"] = pd.to_datetime(
        diario["date"]
    )

    diario = diario.sort_values("date")

    series = load_monitoring_table(
        "alertas_series.csv"
    )

    sucursales = load_monitoring_table(
        "alertas_sucursal.csv"
    )

    familias = load_monitoring_table(
        "alertas_familia.csv"
    )

    persistencia = load_monitoring_table(
        "persistencia_temporal.csv"
    )

    alertas = load_monitoring_table(
        "alertas_temporales.csv"
    )

    st.caption(
        f"Modelo Champion V{resumen['model_version']} "
        f"| Monitoreo: {inicio:%d/%m/%Y} "
        f"al {fin:%d/%m/%Y}"
    )

    render_kpis(
        metricas,
        resumen,
        umbrales
    )

    render_additional_metrics(
        metricas
    )

    diario_filtrado = render_date_filter(
        diario,
        resumen
    )

    if not diario_filtrado.empty:

        render_wape_evolution(
            diario_filtrado,
            umbrales,
            resumen
        )

        c1, c2 = st.columns([1.3, 1])

        with c1:

            render_sales_comparison(
                diario_filtrado
            )

        with c2:

            render_daily_bias(
                diario_filtrado
            )

    render_heatmap(
        series,
        umbrales
    )

    render_segment_performance(
        sucursales,
        familias
    )

    render_persistence(
        diario,
        persistencia,
        resumen,
        umbrales
    )

    render_temporal_alerts(
        alertas
    )

    render_simulations(
        umbrales
    )

    render_operational_decision(
        resumen
    )

    with st.expander(
        "Consultar y exportar desempeno por serie"
    ):

        st.dataframe(
            series,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Descargar desempeno por serie",
            data=dataframe_to_csv(series),
            file_name="desempeno_series.csv",
            mime="text/csv",
            icon=":material/download:"
        )

        st.download_button(
            "Descargar monitoreo diario",
            data=dataframe_to_csv(diario_filtrado),
            file_name="monitoreo_predictivo_diario.csv",
            mime="text/csv",
            icon=":material/download:"
        )

    render_methodology()

    st.caption(
        "Fuente: monitoreo automatizado del modelo "
        "y simulaciones del notebook "
        "04_monitoreo_drift."
    )