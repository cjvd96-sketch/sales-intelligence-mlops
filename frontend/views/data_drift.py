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
    format_number
)

from components.data_loader import (
    load_monitoring_summary,
    load_monitoring_table,
    load_monitoring_policy,
    load_metric,
    dataframe_to_csv
)


# ==================================================
# 1. CONFIGURACION
# ==================================================

ESTADOS = [
    "NORMAL",
    "ADVERTENCIA",
    "CRITICO",
    "NO EVALUABLE"
]

NOMBRES_ESTADOS = {
    "NORMAL": "Normal",
    "ADVERTENCIA": "Advertencia",
    "CRITICO": "Crítico",
    "NO EVALUABLE": "No evaluable"
}


# ==================================================
# 2. CARGA DE RESULTADOS
# ==================================================

def cargar_resultados():

    general = load_monitoring_table(
        "data_drift_general.csv"
    )

    estacional = load_monitoring_table(
        "data_drift_estacional.csv"
    )

    comparacion = load_monitoring_table(
        "comparacion_drift.csv"
    )

    grupos = comparacion[
        ["Variable", "Grupo_Comercial"]
    ].drop_duplicates()

    for tabla in [general, estacional]:

        if "Grupo_Comercial" not in tabla.columns:

            tabla["Grupo_Comercial"] = (
                tabla["Variable"].map(
                    grupos.set_index(
                        "Variable"
                    )["Grupo_Comercial"]
                )
            )

    return general, estacional, comparacion


# ==================================================
# 3. FILTROS
# ==================================================

def render_filters(general, estacional):

    with st.container(border=True):

        c1, c2, c3 = st.columns(
            [1.3, 1.3, 1]
        )

        with c1:

            referencia = st.selectbox(
                "Referencia de comparación",
                options=[
                    "Estacional",
                    "General"
                ],
                key="drift_reference"
            )

        datos = (
            estacional.copy()
            if referencia == "Estacional"
            else general.copy()
        )

        grupos = sorted(
            datos["Grupo_Comercial"]
            .dropna()
            .unique()
            .tolist()
        )

        with c2:

            grupos_seleccionados = st.multiselect(
                "Grupo comercial",
                options=grupos,
                placeholder="Todos los grupos",
                key="drift_groups"
            )

        with c3:

            estados_seleccionados = st.multiselect(
                "Estado PSI",
                options=ESTADOS,
                format_func=lambda x:
                    NOMBRES_ESTADOS[x],
                placeholder="Todos los estados",
                key="drift_status"
            )

    if grupos_seleccionados:

        datos = datos[
            datos["Grupo_Comercial"].isin(
                grupos_seleccionados
            )
        ]

    if estados_seleccionados:

        datos = datos[
            datos["Estado_PSI"].isin(
                estados_seleccionados
            )
        ]

    return (
        datos.copy(),
        referencia
    )


# ==================================================
# 4. INDICADORES PRINCIPALES
# ==================================================

def render_kpis(datos):

    normales = int(
        (datos["Estado_PSI"] == "NORMAL").sum()
    )

    advertencias = int(
        (
            datos["Estado_PSI"]
            == "ADVERTENCIA"
        ).sum()
    )

    criticos = int(
        (
            datos["Estado_PSI"]
            == "CRITICO"
        ).sum()
    )

    no_evaluables = int(
        (
            datos["Estado_PSI"]
            == "NO EVALUABLE"
        ).sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        kpi_card(
            label="Predictores evaluados",
            value=format_number(len(datos)),
            detail="Selección actual",
            icon="database",
            accent=True
        )

    with c2:

        kpi_card(
            label="Variables normales",
            value=format_number(normales),
            detail="Distribución estable",
            icon="check",
            delta="NORMAL",
            delta_type="success"
        )

    with c3:

        kpi_card(
            label="En advertencia",
            value=format_number(advertencias),
            detail="Requieren seguimiento",
            icon="alert",
            delta="ADVERTENCIA",
            delta_type="warning"
        )

    with c4:

        kpi_card(
            label="Variables críticas",
            value=format_number(criticos),
            detail="Cambio significativo",
            icon="drift",
            delta="CRITICO",
            delta_type="danger"
        )

    if no_evaluables > 0:

        st.warning(
            f"Variables no evaluables: "
            f"{no_evaluables}"
        )


# ==================================================
# 5. RANKING DE VARIABLES POR PSI
# ==================================================

def render_psi_ranking(datos, politica):

    with st.container(border=True):

        section_header(
            "Ranking de variables por PSI",
            "Magnitud del cambio estadístico",
            icon="drift"
        )

        evaluables = datos[
            np.isfinite(datos["PSI"])
        ].copy()

        excluir_temporales = st.checkbox(
            "Excluir variables temporales del ranking",
            value=True,
            key="drift_exclude_temporal"
        )

        if excluir_temporales:

            evaluables = evaluables[
                evaluables["Grupo_Comercial"]
                != "Temporal"
            ].copy()

        if evaluables.empty:

            st.info(
                "No existen variables con PSI evaluable."
            )

            return

        top = st.selectbox(
            "Cantidad de variables",
            options=[10, 15, 20, 42],
            index=1,
            key="drift_top"
        )

        tabla = (
            evaluables.nlargest(top, "PSI")
            .sort_values("PSI")
        )

        fig = go.Figure(

            go.Bar(

                x=tabla["PSI"],

                y=tabla["Variable"],

                orientation="h",

                marker_color=[
                    STATUS_COLORS.get(
                        estado,
                        COLORS["neutral"]
                    )
                    for estado in tabla["Estado_PSI"]
                ],

                customdata=tabla[
                    "Estado_PSI"
                ].tolist(),

                text=[
                    format_number(v, 3)
                    for v in tabla["PSI"]
                ],

                textposition="outside",

                cliponaxis=False,

                hovertemplate=(
                    "%{y}<br>"
                    "PSI: %{x:.4f}<br>"
                    "Estado: %{customdata}"
                    "<extra></extra>"
                )
            )
        )

        warning = politica[
            "data_drift"
        ]["warning"]

        critical = politica[
            "data_drift"
        ]["critical"]

        fig.add_vline(
            x=warning,
            line_dash="dash",
            line_color=COLORS["warning"]
        )

        fig.add_vline(
            x=critical,
            line_dash="dash",
            line_color=COLORS["danger"]
        )

        style_chart(
            fig,
            height=max(350, len(tabla) * 24 + 70),
            showlegend=False
        )

        fig.update_xaxes(
            title_text="Population Stability Index",
            range=[
                0,
                max(
                    tabla["PSI"].max(),
                    critical
                ) * 1.20
            ]
        )

        fig.update_yaxes(
            automargin=True,
            showgrid=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            f"Advertencia: PSI ≥ {warning:.2f} | "
            f"Crítico: PSI ≥ {critical:.2f}"
        )


# ==================================================
# 6. DISTRIBUCION DE ESTADOS
# ==================================================

def render_status_distribution(datos):

    with st.container(border=True):

        section_header(
            "Estado de los predictores",
            "Distribución por nivel de riesgo",
            icon="layers"
        )

        tabla = (
            datos["Estado_PSI"]
            .value_counts()
            .reindex(ESTADOS, fill_value=0)
            .reset_index()
        )

        tabla.columns = [
            "Estado",
            "Cantidad"
        ]

        tabla = tabla[
            tabla["Cantidad"] > 0
        ]

        fig = go.Figure(

            go.Pie(

                labels=[
                    NOMBRES_ESTADOS.get(e, e)
                    for e in tabla["Estado"]
                ],

                values=tabla["Cantidad"],

                hole=0.68,

                sort=False,

                marker=dict(
                    colors=[
                        STATUS_COLORS.get(
                            e,
                            COLORS["neutral"]
                        )
                        for e in tabla["Estado"]
                    ],
                    line=dict(
                        color="#FFFFFF",
                        width=2
                    )
                ),

                textinfo="percent",

                hovertemplate=(
                    "%{label}<br>"
                    "Variables: %{value}<br>"
                    "Participación: %{percent}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(fig, height=310)

        fig.add_annotation(
            text=f"<b>{len(datos)}</b>",
            x=0.5,
            y=0.5,
            font=dict(size=30),
            showarrow=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True
        )


# ==================================================
# 7. COMPARACION GENERAL VS ESTACIONAL
# ==================================================

def render_seasonal_comparison(
    comparacion,
    variables
):

    with st.container(border=True):

        section_header(
            "Comparación general vs. estacional",
            "Control de los cambios de calendario",
            icon="forecast"
        )

        tabla = comparacion[
            comparacion["Variable"].isin(
                variables
            )
        ].copy()

        tabla = tabla.dropna(
            subset=[
                "PSI_General",
                "PSI_Estacional"
            ],
            how="all"
        )

        if tabla.empty:

            st.info(
                "No hay resultados comparables."
            )

            return

        tabla["PSI_Maximo"] = tabla[
            [
                "PSI_General",
                "PSI_Estacional"
            ]
        ].max(axis=1)

        tabla = (
            tabla.nlargest(
                15, "PSI_Maximo"
            )
            .sort_values(
                "PSI_Maximo"
            )
        )

        fig = go.Figure()

        fig.add_trace(

            go.Bar(
                x=tabla["PSI_General"],
                y=tabla["Variable"],
                name="Referencia general",
                orientation="h",
                marker_color=COLORS["steel_light"]
            )
        )

        fig.add_trace(

            go.Bar(
                x=tabla["PSI_Estacional"],
                y=tabla["Variable"],
                name="Referencia estacional",
                orientation="h",
                marker_color=COLORS["primary"]
            )
        )

        style_chart(
            fig,
            height=440
        )

        fig.update_layout(
            barmode="group"
        )

        fig.update_xaxes(
            title_text="PSI"
        )

        fig.update_yaxes(
            automargin=True,
            showgrid=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "La referencia estacional compara "
            "el monitoreo con fechas equivalentes "
            "del histórico de entrenamiento."
        )


# ==================================================
# 8. ANALISIS POR GRUPO COMERCIAL
# ==================================================

def render_commercial_groups(datos):

    with st.container(border=True):

        section_header(
            "Drift por grupo comercial",
            "Concentración de cambios estadísticos",
            icon="sales"
        )

        tabla = pd.crosstab(
            datos["Grupo_Comercial"],
            datos["Estado_PSI"]
        ).reindex(
            columns=ESTADOS,
            fill_value=0
        )

        if tabla.empty:

            st.info(
                "No existen grupos disponibles."
            )

            return

        fig = go.Figure()

        for estado in ESTADOS:

            fig.add_trace(

                go.Bar(

                    x=tabla.index.tolist(),

                    y=tabla[estado],

                    name=NOMBRES_ESTADOS[estado],

                    marker_color=STATUS_COLORS.get(
                        estado,
                        COLORS["neutral"]
                    ),

                    hovertemplate=(
                        "%{x}<br>"
                        "Variables: %{y}"
                        "<extra></extra>"
                    )
                )
            )

        style_chart(
            fig,
            height=440
        )

        fig.update_layout(
            barmode="stack"
        )

        fig.update_yaxes(
            title_text="Cantidad de predictores",
            dtick=1
        )

        fig.update_xaxes(
            tickangle=-30
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ==================================================
# 9. ALERTAS COMERCIALES
# ==================================================

def render_commercial_alerts(
    comparacion,
    resumen
):

    with st.container(border=True):

        section_header(
            "Alertas comerciales de Data Drift",
            "Interpretación de los cambios estadísticos",
            icon="bell"
        )

        alertas = comparacion[
            comparacion["Interpretacion"]
            == "ALERTA COMERCIAL"
        ].copy()

        seguimiento = comparacion[
            comparacion["Interpretacion"]
            == "SEGUIMIENTO"
        ].copy()

        temporales = comparacion[
            comparacion["Interpretacion"]
            == "CAMBIO TEMPORAL"
        ].copy()

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Drift comercial crítico",
            len(alertas)
        )

        c2.metric(
            "Variables en seguimiento",
            len(seguimiento)
        )

        c3.metric(
            "Cambios temporales",
            len(temporales)
        )

        st.caption(
            "Indicadores globales de la ejecución "
            "completa, independientes de los filtros."
        )

        if len(alertas) != resumen[
            "critical_commercial_drift"
        ]:

            st.warning(
                "Revisar la consistencia entre "
                "las alertas y el resumen automatizado."
            )

        if not alertas.empty:

            columnas = [
                "Variable",
                "Grupo_Comercial",
                "PSI_General",
                "PSI_Estacional",
                "Interpretacion"
            ]

            tabla = alertas[columnas].sort_values(
                "PSI_Estacional",
                ascending=False
            )

            st.dataframe(
                tabla,
                hide_index=True,
                use_container_width=True,
                column_config={

                    "PSI_General":
                        st.column_config.NumberColumn(
                            "PSI general",
                            format="%.4f"
                        ),

                    "PSI_Estacional":
                        st.column_config.NumberColumn(
                            "PSI estacional",
                            format="%.4f"
                        )
                }
            )

        else:

            st.success(
                "No se identificaron alertas "
                "comerciales críticas."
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
            f"Decisión operativa global: {decision}",
            estado
        )

        st.caption(
            "La decisión integra Data Drift, "
            "desempeño predictivo, persistencia "
            "temporal y calidad de datos."
        )


# ==================================================
# 10. SIMULACIONES DE DATA DRIFT
# ==================================================

def render_simulations(politica):

    with st.container(border=True):

        section_header(
            "Simulación de Data Drift",
            "Escenarios controlados de cambio promocional",
            icon="target"
        )

        try:

            tabla = load_metric(
                "54_data_drift_simulado.csv"
            )

        except FileNotFoundError:

            st.warning(
                "No está disponible el archivo "
                "de simulaciones del notebook."
            )

            return

        requeridas = {
            "Escenario",
            "Variable",
            "PSI",
            "Estado_PSI"
        }

        if not requeridas.issubset(
            tabla.columns
        ):

            st.warning(
                "Revisar las columnas del archivo "
                "de simulaciones."
            )

            return

        variables = sorted(
            tabla["Variable"]
            .dropna()
            .unique()
            .tolist()
        )

        if not variables:

            st.info(
                "No existen variables simuladas."
            )

            return

        indice = (
            variables.index("onpromotion")
            if "onpromotion" in variables
            else 0
        )

        variable = st.selectbox(
            "Variable analizada",
            options=variables,
            index=indice,
            key="drift_sim_variable"
        )

        datos = tabla[
            tabla["Variable"] == variable
        ].copy()

        fig = go.Figure(

            go.Bar(

                x=datos["Escenario"],

                y=datos["PSI"],

                marker_color=[
                    STATUS_COLORS.get(
                        estado,
                        COLORS["neutral"]
                    )
                    for estado in datos["Estado_PSI"]
                ],

                text=[
                    format_number(v, 4)
                    for v in datos["PSI"]
                ],

                textposition="outside",

                cliponaxis=False
            )
        )

        fig.add_hline(
            y=politica["data_drift"]["warning"],
            line_dash="dash",
            line_color=COLORS["warning"]
        )

        fig.add_hline(
            y=politica["data_drift"]["critical"],
            line_dash="dash",
            line_color=COLORS["danger"]
        )

        style_chart(
            fig,
            height=310,
            showlegend=False
        )

        fig.update_yaxes(
            title_text="PSI",
            rangemode="tozero"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.dataframe(
            datos[
                [
                    "Escenario",
                    "Variable",
                    "PSI",
                    "Estado_PSI"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )

        st.info(
            "Estos escenarios fueron generados "
            "artificialmente para comprobar la "
            "capacidad de detección del sistema. "
            "No representan eventos comerciales reales."
        )


# ==================================================
# 11. DETALLE ESTADISTICO
# ==================================================

def render_statistical_detail(datos):

    with st.container(border=True):

        section_header(
            "Detalle estadístico de predictores",
            "Resultados completos del monitoreo",
            icon="database"
        )

        busqueda = st.text_input(
            "Buscar variable",
            placeholder="Ejemplo: onpromotion, lag_7",
            key="drift_search"
        )

        tabla = datos.copy()

        if busqueda:

            tabla = tabla[
                tabla["Variable"].str.contains(
                    busqueda,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        tabla = tabla.sort_values(
            "PSI",
            ascending=False
        )

        columnas_preferidas = [

            "Variable",

            "Grupo_Comercial",

            "Tipo",

            "PSI",

            "Estado_PSI",

            "KS",

            "KS_P_Valor",

            "Chi2",

            "Chi2_P_Valor",

            "Wasserstein",

            "Nulos_Referencia_Pct",

            "Nulos_Actual_Pct",

            "Variacion_Nulos_PP",

            "Nuevas_Categorias",

            "Detalle_Nuevas_Categorias"
        ]

        columnas = [
            c
            for c in columnas_preferidas
            if c in tabla.columns
        ]

        def color_estado(valor):

            color = STATUS_COLORS.get(
                valor,
                COLORS["neutral"]
            )

            return (
                f"color: {color}; "
                "font-weight: bold;"
            )

        visualizacion = (
            tabla[columnas]
            .style.map(
                color_estado,
                subset=["Estado_PSI"]
            )
        )

        st.dataframe(
            visualizacion,
            hide_index=True,
            use_container_width=True,
            height=430,
            column_config={

                "PSI":
                    st.column_config.NumberColumn(
                        "PSI",
                        format="%.4f"
                    ),

                "KS":
                    st.column_config.NumberColumn(
                        "KS",
                        format="%.4f"
                    ),

                "KS_P_Valor":
                    st.column_config.NumberColumn(
                        "KS p-valor",
                        format="%.6f"
                    ),

                "Chi2_P_Valor":
                    st.column_config.NumberColumn(
                        "Chi² p-valor",
                        format="%.6f"
                    )
            }
        )

        st.download_button(
            "Descargar detalle de Data Drift",
            data=dataframe_to_csv(tabla),
            file_name="data_drift_detalle.csv",
            mime="text/csv",
            icon=":material/download:"
        )


# ==================================================
# 12. METODOLOGIA
# ==================================================

def render_methodology():

    with st.expander(
        "Consultar metodología y criterios estadísticos"
    ):

        st.markdown(
            """
            **Population Stability Index (PSI)**

            Mide las diferencias entre las
            distribuciones de referencia y monitoreo.

            **Kolmogorov-Smirnov (KS)**

            Evalúa las diferencias entre las
            distribuciones acumuladas de variables
            numéricas.

            **Chi-cuadrado**

            Evalúa cambios en las frecuencias
            de variables categóricas, cuando se
            cumplen los supuestos de la prueba.

            **Distancia de Wasserstein**

            Cuantifica diferencias entre
            distribuciones numéricas en las
            unidades de la variable.

            **Referencia estacional**

            Reduce la influencia de diferencias
            de calendario mediante la comparación
            de fechas equivalentes.

            La detección de Data Drift no implica
            necesariamente Concept Drift ni
            deterioro predictivo.

            El reentrenamiento requiere evaluación
            adicional y aprobación.
            """
        )


# ==================================================
# 13. PAGINA PRINCIPAL
# ==================================================

def render():

    page_header(
        "Data Drift",
        "Estabilidad estadística de los datos",
        icon="drift"
    )

    resumen = load_monitoring_summary()

    politica = load_monitoring_policy()

    general, estacional, comparacion = (
        cargar_resultados()
    )

    st.caption(
        f"Modelo Champion V{resumen['model_version']} "
        f"| {len(estacional)} predictores "
        f"| Monitoreo: "
        f"{resumen['monitoring_start']} al "
        f"{resumen['monitoring_end']}"
    )

    datos, referencia = render_filters(
        general,
        estacional
    )

    if datos.empty:

        st.warning(
            "No existen variables para "
            "los filtros seleccionados."
        )

        return

    render_kpis(datos)

    st.caption(
        f"Referencia activa: {referencia}. "
        "Los indicadores superiores responden "
        "a los filtros seleccionados."
    )

    c1, c2 = st.columns([1.65, 1])

    with c1:

        render_psi_ranking(
            datos,
            politica
        )

    with c2:

        render_status_distribution(datos)

    c3, c4 = st.columns([1.35, 1])

    with c3:

        render_seasonal_comparison(
            comparacion,
            datos["Variable"].tolist()
        )

    with c4:

        render_commercial_groups(datos)

    render_commercial_alerts(
        comparacion,
        resumen
    )

    render_simulations(politica)

    render_statistical_detail(datos)

    render_methodology()

    st.caption(
        "Fuente: resultados automatizados "
        "del monitoreo y simulaciones "
        "del notebook 04_monitoreo_drift."
    )