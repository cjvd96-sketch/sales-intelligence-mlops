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
    dataframe_to_csv
)


# ==================================================
# 1. CONFIGURACION
# ==================================================

ESTADOS = [
    "CRITICO",
    "ADVERTENCIA",
    "NO EVALUABLE",
    "NORMAL"
]

PRIORIDADES = {
    1: "Alta",
    2: "Media",
    3: "Revision de calidad"
}

FAMILIAS = {
    "GROCERY I": "Abarrotes",
    "BEVERAGES": "Bebidas",
    "PRODUCE": "Frutas y verduras",
    "CLEANING": "Limpieza",
    "DAIRY": "Lácteos",
    "BREAD/BAKERY": "Panadería"
}


# ==================================================
# 2. CARGA DE ALERTAS
# ==================================================

def cargar_alertas():

    tabla = load_monitoring_table(
        "motor_alertas.csv"
    ).copy()

    requeridas = {
        "Alerta_ID",
        "Fecha",
        "Origen",
        "Entidad",
        "Indicador",
        "Valor",
        "Estado",
        "Recomendacion",
        "Version_Modelo",
        "Prioridad"
    }

    faltantes = requeridas.difference(
        tabla.columns
    )

    if faltantes:

        raise ValueError(
            f"Columnas faltantes: {sorted(faltantes)}"
        )

    tabla["Fecha"] = pd.to_datetime(
        tabla["Fecha"],
        errors="coerce"
    )

    tabla["Prioridad"] = pd.to_numeric(
        tabla["Prioridad"],
        errors="coerce"
    )

    tabla["Estado"] = (
        tabla["Estado"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    tabla["Nivel_Prioridad"] = (
        tabla["Prioridad"]
        .map(PRIORIDADES)
        .fillna("Sin clasificar")
    )

    tabla["Entidad"] = (
        tabla["Entidad"].astype(str)
    )

    return tabla.sort_values(
        ["Prioridad", "Fecha"],
        ascending=[True, False]
    ).reset_index(drop=True)


# ==================================================
# 3. INDICADORES GLOBALES
# ==================================================

def render_kpis(alertas, resumen):

    criticas = int(
        (alertas["Estado"] == "CRITICO").sum()
    )

    advertencias = int(
        (
            alertas["Estado"]
            == "ADVERTENCIA"
        ).sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        kpi_card(
            label="Alertas integradas",
            value=format_number(len(alertas)),
            detail="Monitoreo completo",
            icon="bell",
            accent=True
        )

    with c2:

        kpi_card(
            label="Alertas críticas",
            value=format_number(criticas),
            icon="alert",
            delta="Prioridad alta",
            delta_type="danger"
        )

    with c3:

        kpi_card(
            label="Advertencias",
            value=format_number(advertencias),
            icon="drift",
            delta="Requieren seguimiento",
            delta_type="warning"
        )

    with c4:

        kpi_card(
            label="Drift comercial crítico",
            value=format_number(
                resumen["critical_commercial_drift"]
            ),
            detail="Predictores identificados",
            icon="target",
            accent=True
        )

    st.caption(
        "Indicadores globales del monitoreo. "
        "No se modifican con los filtros "
        "del centro de alertas."
    )

    if len(alertas) != resumen["total_alerts"]:

        st.warning(
            "La cantidad de alertas no coincide "
            "con el resumen automatizado."
        )


# ==================================================
# 4. DECISION OPERATIVA
# ==================================================

def render_decision(resumen, politica):

    with st.container(border=True):

        section_header(
            "Decisión operativa",
            "Recomendación integrada del sistema MLOps",
            icon="layers"
        )

        decision = resumen["Decision"]

        estado = {

            "MANTENER MODELO":
                "NORMAL",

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

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Estado predictivo",
            resumen["predictive_status"]
        )

        c2.metric(
            "Persistencia crítica",
            (
                str(
                    resumen[
                        "max_consecutive_critical_days"
                    ]
                )
                + " días"
            )
        )

        c3.metric(
            "Umbral de persistencia",
            (
                str(
                    politica["performance"][
                        "consecutive_critical_days"
                    ]
                )
                + " días"
            )
        )

        c4.metric(
            "Reentrenamiento automático",
            (
                "Sí"
                if resumen.get("Reentrenar") is True
                else "No"
            )
        )

        st.markdown(
            "**Motivo de la decisión**"
        )

        st.write(
            resumen.get(
                "Motivo",
                "Consultar resultados del monitoreo."
            )
        )

        st.caption(
            "La decisión corresponde al periodo "
            "histórico evaluado y no constituye "
            "una alerta en tiempo real."
        )


# ==================================================
# 5. DISTRIBUCION POR ORIGEN
# ==================================================

def render_origin_distribution(alertas):

    with st.container(border=True):

        section_header(
            "Alertas por origen",
            "Distribución de riesgos detectados",
            icon="bell"
        )

        tabla = pd.crosstab(
            alertas["Origen"],
            alertas["Estado"]
        )

        if tabla.empty:

            st.info(
                "No existen alertas disponibles."
            )

            return

        tabla["Total"] = tabla.sum(axis=1)

        tabla = tabla.sort_values("Total")

        fig = go.Figure()

        for estado in ESTADOS:

            if estado not in tabla.columns:

                continue

            fig.add_trace(

                go.Bar(

                    x=tabla[estado],

                    y=tabla.index.tolist(),

                    name=estado,

                    orientation="h",

                    marker_color=STATUS_COLORS.get(
                        estado,
                        COLORS["neutral"]
                    ),

                    text=[
                        str(v) if v > 0 else ""
                        for v in tabla[estado]
                    ],

                    textposition="inside",

                    hovertemplate=(
                        "%{y}<br>"
                        "Cantidad: %{x}"
                        "<extra></extra>"
                    )
                )
            )

        style_chart(
            fig,
            height=320
        )

        fig.update_layout(
            barmode="stack"
        )

        fig.update_xaxes(
            title_text="Cantidad de alertas",
            dtick=1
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


# ==================================================
# 6. DISTRIBUCION POR CRITICIDAD
# ==================================================

def render_status_distribution(alertas):

    with st.container(border=True):

        section_header(
            "Distribución de criticidad",
            "Participación por estado",
            icon="layers"
        )

        tabla = (
            alertas["Estado"]
            .value_counts()
            .reset_index()
        )

        tabla.columns = [
            "Estado",
            "Cantidad"
        ]

        if tabla.empty:

            st.info(
                "No existen alertas disponibles."
            )

            return

        fig = go.Figure(

            go.Pie(

                labels=tabla["Estado"],

                values=tabla["Cantidad"],

                hole=0.68,

                sort=False,

                marker=dict(

                    colors=[
                        STATUS_COLORS.get(
                            estado,
                            COLORS["neutral"]
                        )
                        for estado in tabla["Estado"]
                    ],

                    line=dict(
                        color="#FFFFFF",
                        width=2
                    )
                ),

                textinfo="percent",

                hovertemplate=(
                    "%{label}<br>"
                    "Alertas: %{value}<br>"
                    "Participación: %{percent}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=320
        )

        fig.add_annotation(
            text=f"<b>{len(alertas)}</b>",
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


# ==================================================
# 7. SERIES COMERCIALES PRIORITARIAS
# ==================================================

def render_priority_series(politica):

    with st.container(border=True):

        section_header(
            "Series comerciales prioritarias",
            "Segmentos con deterioro predictivo",
            icon="store"
        )

        tabla = load_monitoring_table(
            "alertas_series.csv"
        ).copy()

        warning = float(
            politica["performance"][
                "warning_relative_pct"
            ]
        )

        critical = float(
            politica["performance"][
                "critical_relative_pct"
            ]
        )

        tabla["Degradacion_WAPE_Pct"] = (
            pd.to_numeric(
                tabla["Degradacion_WAPE_Pct"],
                errors="coerce"
            )
        )

        tabla = tabla[
            np.isfinite(
                tabla["Degradacion_WAPE_Pct"]
            )
        ]

        tabla = tabla[
            tabla["Degradacion_WAPE_Pct"]
            >= warning
        ].copy()

        if tabla.empty:

            st.success(
                "No existen series comerciales "
                "con deterioro superior al umbral."
            )

            return

        tabla["Familia"] = (
            tabla["family"]
            .map(FAMILIAS)
            .fillna(tabla["family"])
        )

        tabla["Serie"] = (

            "Sucursal "

            + tabla["store_nbr"].astype(str)

            + " | "

            + tabla["Familia"]
        )

        tabla["Estado"] = np.where(

            tabla["Degradacion_WAPE_Pct"]
            >= critical,

            "CRITICO",

            "ADVERTENCIA"
        )

        prioritarias = tabla.sort_values(
            "Degradacion_WAPE_Pct",
            ascending=False
        )

        primera = prioritarias.iloc[0]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Series prioritarias",
            len(tabla)
        )

        c2.metric(
            "Mayor degradación",
            format_percentage(
                primera["Degradacion_WAPE_Pct"]
            )
        )

        c3.metric(
            "Familias afectadas",
            tabla["family"].nunique()
        )

        st.markdown(
            "**Principal foco de investigación:** "
            + primera["Serie"]
        )

        grafico = (
            prioritarias.head(15)
            .sort_values("Degradacion_WAPE_Pct")
        )

        fig = go.Figure(

            go.Bar(

                x=grafico[
                    "Degradacion_WAPE_Pct"
                ],

                y=grafico["Serie"],

                orientation="h",

                marker_color=[
                    STATUS_COLORS.get(
                        estado,
                        COLORS["neutral"]
                    )
                    for estado in grafico["Estado"]
                ],

                text=[
                    format_percentage(v, 1)
                    for v in grafico[
                        "Degradacion_WAPE_Pct"
                    ]
                ],

                textposition="outside",

                cliponaxis=False
            )
        )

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
            height=max(
                260,
                len(grafico) * 35 + 100
            ),
            showlegend=False
        )

        fig.update_xaxes(
            title_text="Degradación relativa del WAPE",
            ticksuffix="%",
            range=[
                0,
                max(
                    critical,
                    grafico[
                        "Degradacion_WAPE_Pct"
                    ].max()
                ) * 1.25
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

        st.dataframe(
            prioritarias[
                [
                    "store_nbr",
                    "Familia",
                    "WAPE_Referencia",
                    "WAPE_Monitoreo",
                    "Degradacion_WAPE_Pct",
                    "Estado"
                ]
            ],
            hide_index=True,
            use_container_width=True,
            column_config={

                "store_nbr":
                    "Sucursal",

                "WAPE_Referencia":
                    st.column_config.NumberColumn(
                        "WAPE referencia (%)",
                        format="%.2f"
                    ),

                "WAPE_Monitoreo":
                    st.column_config.NumberColumn(
                        "WAPE monitoreo (%)",
                        format="%.2f"
                    ),

                "Degradacion_WAPE_Pct":
                    st.column_config.NumberColumn(
                        "Degradación (%)",
                        format="%.2f"
                    )
            }
        )

        st.caption(
            "La priorización considera la degradación "
            "predictiva relativa, no la pérdida "
            "económica de cada serie."
        )

        st.download_button(
            "Descargar series prioritarias",
            data=dataframe_to_csv(prioritarias),
            file_name="series_prioritarias.csv",
            mime="text/csv",
            icon=":material/download:"
        )


# ==================================================
# 8. MATRIZ DE PRIORIDADES
# ==================================================

def render_priority_matrix(alertas):

    with st.container(border=True):

        section_header(
            "Matriz de prioridades",
            "Concentración de alertas por origen",
            icon="target"
        )

        matriz = pd.crosstab(
            alertas["Origen"],
            alertas["Estado"]
        ).reindex(
            columns=ESTADOS,
            fill_value=0
        )

        if matriz.empty:

            st.info(
                "No existen alertas disponibles."
            )

            return

        valores = matriz.to_numpy()

        colores = np.zeros(
            valores.shape,
            dtype=float
        )

        for j, estado in enumerate(
            matriz.columns
        ):

            nivel = {

                "NORMAL": 1,

                "NO EVALUABLE": 2,

                "ADVERTENCIA": 3,

                "CRITICO": 4

            }.get(estado, 0)

            colores[:, j] = np.where(

                valores[:, j] > 0,

                nivel,

                0
            )

        fig = go.Figure(

            go.Heatmap(

                z=colores,

                x=matriz.columns.tolist(),

                y=matriz.index.tolist(),

                text=valores.astype(str),

                texttemplate="%{text}",

                textfont=dict(
                    size=15,
                    color="#101828"
                ),

                customdata=valores,

                colorscale=[

                    [0.0000, "#F2F4F7"],
                    [0.1249, "#F2F4F7"],

                    [0.1250, "#CBEBD8"],
                    [0.3749, "#CBEBD8"],

                    [0.3750, "#DCE3EC"],
                    [0.6249, "#DCE3EC"],

                    [0.6250, "#FDE7BA"],
                    [0.8749, "#FDE7BA"],

                    [0.8750, "#F6B9B9"],
                    [1.0000, "#F6B9B9"]
                ],

                zmin=0,

                zmax=4,

                xgap=5,

                ygap=5,

                showscale=False,

                hovertemplate=(
                    "Origen: %{y}<br>"
                    "Estado: %{x}<br>"
                    "Alertas: %{customdata}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=max(
                260,
                len(matriz) * 45 + 90
            ),
            showlegend=False
        )

        fig.update_xaxes(
            side="top"
        )

        fig.update_yaxes(
            autorange="reversed",
            automargin=True,
            showgrid=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "Cada celda muestra la cantidad de "
            "alertas. El color representa "
            "su nivel de criticidad."
        )


# ==================================================
# 9. FILTROS DEL CENTRO DE ALERTAS
# ==================================================

def render_alert_filters(alertas):

    with st.container(border=True):

        section_header(
            "Centro integrado de alertas",
            "Consulta y priorización operativa",
            icon="bell"
        )

        c1, c2, c3 = st.columns(3)

        with c1:

            estados = st.multiselect(
                "Estado",
                options=sorted(
                    alertas["Estado"]
                    .dropna().unique()
                ),
                placeholder="Todos los estados",
                key="alerts_status"
            )

        with c2:

            origenes = st.multiselect(
                "Origen",
                options=sorted(
                    alertas["Origen"]
                    .dropna().unique()
                ),
                placeholder="Todos los orígenes",
                key="alerts_origin"
            )

        with c3:

            prioridades = st.multiselect(
                "Prioridad",
                options=sorted(
                    alertas["Prioridad"]
                    .dropna().unique().tolist()
                ),
                format_func=lambda x: (
                    PRIORIDADES.get(
                        int(x),
                        str(x)
                    )
                ),
                placeholder="Todas las prioridades",
                key="alerts_priority"
            )

        c4, c5 = st.columns(2)

        with c4:

            entidades = st.multiselect(
                "Entidad",
                options=sorted(
                    alertas["Entidad"]
                    .dropna().unique()
                ),
                placeholder="Todas las entidades",
                key="alerts_entities"
            )

        with c5:

            busqueda = st.text_input(
                "Buscar alerta",
                placeholder=(
                    "Ejemplo: CLEANING, 49, "
                    "onpromotion"
                ),
                key="alerts_search"
            )

        tabla = alertas.copy()

        if estados:

            tabla = tabla[
                tabla["Estado"].isin(estados)
            ]

        if origenes:

            tabla = tabla[
                tabla["Origen"].isin(origenes)
            ]

        if prioridades:

            tabla = tabla[
                tabla["Prioridad"].isin(
                    prioridades
                )
            ]

        if entidades:

            tabla = tabla[
                tabla["Entidad"].isin(entidades)
            ]

        if busqueda:

            texto = (

                tabla["Entidad"].astype(str)

                + " "

                + tabla["Indicador"].astype(str)

                + " "

                + tabla["Recomendacion"].astype(str)
            )

            tabla = tabla[
                texto.str.contains(
                    busqueda,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        st.caption(
            f"{len(tabla)} alertas seleccionadas "
            f"de {len(alertas)} alertas totales."
        )

    return tabla.copy()


# ==================================================
# 10. TABLA DE ALERTAS
# ==================================================

def render_alert_table(tabla):

    with st.container(border=True):

        section_header(
            "Detalle de alertas",
            "Resultados del motor de monitoreo",
            icon="database"
        )

        if tabla.empty:

            st.info(
                "No existen alertas para "
                "los filtros seleccionados."
            )

            return

        columnas = [

            "Alerta_ID",

            "Fecha",

            "Origen",

            "Entidad",

            "Indicador",

            "Valor",

            "Estado",

            "Nivel_Prioridad",

            "Recomendacion"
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

                subset=["Estado"]
            )
        )

        st.dataframe(
            visualizacion,
            hide_index=True,
            use_container_width=True,
            height=420,
            column_config={

                "Alerta_ID":
                    "ID",

                "Fecha":
                    st.column_config.DatetimeColumn(
                        "Fecha",
                        format="DD/MM/YYYY"
                    ),

                "Valor":
                    st.column_config.NumberColumn(
                        "Valor",
                        format="%.4f"
                    ),

                "Nivel_Prioridad":
                    "Prioridad",

                "Recomendacion":
                    "Recomendación"
            }
        )

        st.caption(
            "El significado y la unidad del valor "
            "dependen del indicador de cada alerta."
        )

        st.download_button(
            "Descargar alertas seleccionadas",
            data=dataframe_to_csv(tabla),
            file_name="alertas_comerciales.csv",
            mime="text/csv",
            icon=":material/download:"
        )


# ==================================================
# 11. RECOMENDACIONES DE ACTUACION
# ==================================================

def render_recommendations(tabla):

    with st.container(border=True):

        section_header(
            "Recomendaciones de actuación",
            "Consulta individual de las alertas",
            icon="check"
        )

        if tabla.empty:

            st.info(
                "Selecciona una alerta disponible."
            )

            return

        datos = tabla.reset_index(drop=True)

        indice = st.selectbox(
            "Seleccionar alerta",
            options=list(datos.index),
            format_func=lambda i: (

                str(datos.loc[i, "Alerta_ID"])

                + " | "

                + str(datos.loc[i, "Entidad"])

                + " | "

                + str(datos.loc[i, "Indicador"])
            ),
            key="alerts_selected_item"
        )

        alerta = datos.loc[indice]

        estado = str(
            alerta["Estado"]
        )

        status_box(
            f"Estado de la alerta: {estado}",
            estado
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Indicador",
            str(alerta["Indicador"])
        )

        valor = pd.to_numeric(
            alerta["Valor"],
            errors="coerce"
        )

        c2.metric(
            "Valor registrado",
            (
                format_number(valor, 4)
                if pd.notna(valor)
                else "N/D"
            )
        )

        c3.metric(
            "Prioridad",
            str(alerta["Nivel_Prioridad"])
        )

        st.markdown(
            "**Entidad afectada:** "
            + str(alerta["Entidad"])
        )

        st.markdown(
            "**Origen de la alerta:** "
            + str(alerta["Origen"])
        )

        st.markdown(
            "**Recomendación del motor:**"
        )

        st.info(
            str(alerta["Recomendacion"])
        )

        st.markdown(
            "**Versión del modelo:** "
            + str(alerta["Version_Modelo"])
        )

        st.caption(
            "La recomendación constituye una "
            "propuesta de actuación. Su ejecución "
            "requiere revisión humana."
        )


# ==================================================
# 12. PLAN DE ACTUACION PROPUESTO
# ==================================================

def render_action_plan(alertas):

    with st.container(border=True):

        section_header(
            "Plan de actuación propuesto",
            "Organización de acciones de seguimiento",
            icon="calendar"
        )

        tabla = alertas[
            [
                "Alerta_ID",
                "Entidad",
                "Origen",
                "Indicador",
                "Estado",
                "Nivel_Prioridad",
                "Recomendacion"
            ]
        ].copy()

        tabla["Plazo_Sugerido"] = (

            tabla["Estado"].map({

                "CRITICO":
                    "Dentro de 24 horas",

                "ADVERTENCIA":
                    "Dentro de 72 horas",

                "NO EVALUABLE":
                    "Validar disponibilidad de datos",

                "NORMAL":
                    "Seguimiento habitual"
            })

            .fillna("Revisar")
        )

        tabla["Responsable_Sugerido"] = np.where(

            tabla["Origen"].astype(str)
            .str.contains(
                "drift|predictiv",
                case=False,
                regex=True
            ),

            "Equipo BI / MLOps",

            "Equipo BI / Comercial"
        )

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True,
            height=360
        )

        st.download_button(
            "Descargar plan de actuación",
            data=dataframe_to_csv(tabla),
            file_name="plan_actuacion_alertas.csv",
            mime="text/csv",
            icon=":material/download:"
        )

        st.caption(
            "Los responsables y plazos son "
            "sugerencias de gestión, no asignaciones "
            "reales ni compromisos establecidos. "
            "Los plazos comenzarían tras una revisión "
            "operativa de las alertas."
        )


# ==================================================
# 13. METODOLOGIA
# ==================================================

def render_methodology():

    with st.expander(
        "Consultar criterios de priorización"
    ):

        st.markdown(
            """
            **Prioridad alta**

            Alertas clasificadas como críticas
            por el motor de monitoreo.

            **Prioridad media**

            Advertencias que requieren seguimiento
            e investigación.

            **Revisión de calidad**

            Indicadores que no pudieron evaluarse
            correctamente.

            **Decisión integrada**

            Considera cambios estadísticos,
            desempeño predictivo, persistencia
            temporal y calidad de los datos.

            Una alerta estadística no implica
            necesariamente una pérdida comercial.

            La plataforma no ejecuta automáticamente
            acciones comerciales ni reentrenamientos.
            """
        )


# ==================================================
# 14. PAGINA PRINCIPAL
# ==================================================

def render():

    page_header(
        "Alertas comerciales",
        "Centro de gestión de riesgos y decisiones",
        icon="bell"
    )

    resumen = load_monitoring_summary()

    politica = load_monitoring_policy()

    alertas = cargar_alertas()

    st.caption(
        f"Modelo Champion V{resumen['model_version']} "
        f"| Monitoreo histórico: "
        f"{resumen['monitoring_start']} al "
        f"{resumen['monitoring_end']}"
    )

    render_kpis(
        alertas,
        resumen
    )

    render_decision(
        resumen,
        politica
    )

    c1, c2 = st.columns([1.5, 1])

    with c1:

        render_origin_distribution(
            alertas
        )

    with c2:

        render_status_distribution(
            alertas
        )

    render_priority_series(
        politica
    )

    render_priority_matrix(
        alertas
    )

    tabla_filtrada = render_alert_filters(
        alertas
    )

    render_alert_table(
        tabla_filtrada
    )

    render_recommendations(
        tabla_filtrada
    )

    render_action_plan(
        tabla_filtrada
    )

    render_methodology()

    st.caption(
        "Fuente: motor integrado de alertas "
        "del monitoreo automatizado."
    )