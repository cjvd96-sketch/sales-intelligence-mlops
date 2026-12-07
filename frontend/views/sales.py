import numpy as np
import pandas as pd

import streamlit as st
import plotly.graph_objects as go


from components.styles import (
    COLORS,
    CHART_PALETTE,
    page_header,
    section_header,
    kpi_card,
    style_chart,
    format_number,
    format_percentage,
    format_millions
)

from components.data_loader import (
    load_historical_sales,
    filter_sales,
    dataframe_to_csv
)


# ==================================================
# 1. CONFIGURACION COMERCIAL
# ==================================================

MESES = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre"
}

MESES_CORTOS = {
    numero: nombre[:3]
    for numero, nombre in MESES.items()
}

FAMILIAS = {
    "GROCERY I": "Abarrotes",
    "BEVERAGES": "Bebidas",
    "PRODUCE": "Frutas y verduras",
    "CLEANING": "Limpieza",
    "DAIRY": "Lácteos",
    "BREAD/BAKERY": "Panadería"
}


def nombre_familia(family):

    return FAMILIAS.get(family, family)


# ==================================================
# 2. FILTROS COMERCIALES
# ==================================================

def render_filters(historico):

    fecha_min = historico["date"].min().date()

    fecha_max = historico["date"].max().date()

    anios = sorted(
        historico["Anio"].unique().tolist()
    )

    sucursales = sorted(
        historico["store_nbr"].unique().tolist()
    )

    familias = sorted(
        historico["family"].unique().tolist()
    )

    with st.container(border=True):

        c1, c2, c3, c4, c5 = st.columns(
            [1.6, 0.8, 1, 1.1, 1.4]
        )

        with c1:

            fechas = st.date_input(
                "Periodo",
                value=(
                    fecha_min,
                    fecha_max
                ),
                min_value=fecha_min,
                max_value=fecha_max,
                format="DD/MM/YYYY",
                key="sales_period"
            )

        with c2:

            years = st.multiselect(
                "Año",
                options=anios,
                default=[max(anios)],
                placeholder="Todos",
                key="sales_years"
            )

        with c3:

            months = st.multiselect(
                "Mes",
                options=list(MESES),
                format_func=lambda m: MESES[m],
                placeholder="Todos",
                key="sales_months"
            )

        with c4:

            stores = st.multiselect(
                "Sucursal",
                options=sucursales,
                placeholder="Todas",
                key="sales_stores"
            )

        with c5:

            families = st.multiselect(
                "Familia",
                options=familias,
                format_func=nombre_familia,
                placeholder="Todas",
                key="sales_families"
            )

    if len(fechas) != 2:

        st.info(
            "Selecciona una fecha inicial y final."
        )

        st.stop()

    datos = filter_sales(
        historico,
        start_date=fechas[0],
        end_date=fechas[1],
        stores=stores if stores else None,
        families=families if families else None
    )

    if years:

        datos = datos[
            datos["Anio"].isin(years)
        ]

    if months:

        datos = datos[
            datos["Mes"].isin(months)
        ]

    return datos.copy()


# ==================================================
# 3. COMPARACION INTERANUAL
# ==================================================

def comparar_anio_anterior(
    datos,
    historico
):

    actual = datos[
        [
            "date",
            "store_nbr",
            "family",
            "sales"
        ]
    ].copy()

    # Excluir 29 de febrero de la comparacion AA

    actual = actual.loc[
        ~(
            (actual["date"].dt.month == 2)
            &
            (actual["date"].dt.day == 29)
        )
    ].copy()

    actual["Fecha_AA"] = (
        actual["date"]
        - pd.DateOffset(years=1)
    )

    anterior = historico[
        [
            "date",
            "store_nbr",
            "family",
            "sales"
        ]
    ].copy()

    anterior = anterior.rename(columns={
        "date": "Fecha_AA",
        "sales": "Ventas_AA"
    })

    comparativo = actual.merge(
        anterior,
        on=[
            "Fecha_AA",
            "store_nbr",
            "family"
        ],
        how="inner",
        validate="one_to_one"
    )

    comparativo = comparativo.rename(
        columns={
            "sales": "Ventas_Actual"
        }
    )

    ventas_actual = (
        comparativo["Ventas_Actual"].sum()
    )

    ventas_aa = (
        comparativo["Ventas_AA"].sum()
    )

    crecimiento = (
        (ventas_actual / ventas_aa - 1) * 100
        if ventas_aa > 0
        else np.nan
    )

    cobertura = (
        len(comparativo) / len(datos) * 100
        if len(datos) > 0
        else np.nan
    )

    return {
        "tabla": comparativo,
        "ventas_actual": float(ventas_actual),
        "ventas_aa": float(ventas_aa),
        "crecimiento": float(crecimiento),
        "cobertura_pct": float(cobertura),
        "registros_comparables": len(comparativo)
    }


# ==================================================
# 4. INDICADORES COMERCIALES
# ==================================================

def calcular_indicadores(
    datos,
    historico
):

    ventas = datos["sales"].sum()

    dias = datos["date"].nunique()

    total_registros = len(datos)

    registros_promo = int(
        (datos["onpromotion"] > 0).sum()
    )

    promo_pct = (
        registros_promo
        / total_registros
        * 100
        if total_registros > 0
        else np.nan
    )

    promedio_diario = (
        ventas / dias
        if dias > 0
        else np.nan
    )

    aa = comparar_anio_anterior(
        datos,
        historico
    )

    return {

        "ventas": float(ventas),

        "dias": dias,

        "registros": total_registros,

        "sucursales":
            datos["store_nbr"].nunique(),

        "familias":
            datos["family"].nunique(),

        "promedio_diario":
            float(promedio_diario),

        "registros_promo":
            registros_promo,

        "promo_pct":
            float(promo_pct),

        "crecimiento_aa":
            aa["crecimiento"],

        "ventas_aa":
            aa["ventas_aa"],

        "ventas_actual_comparable":
            aa["ventas_actual"],

        "cobertura_aa":
            aa["cobertura_pct"],

        "comparativo":
            aa["tabla"]
    }


# ==================================================
# 5. TARJETAS KPI
# ==================================================

def render_kpis(metricas):

    crecimiento = metricas["crecimiento_aa"]

    if not np.isfinite(crecimiento):

        color_crecimiento = "neutral"

    elif crecimiento >= 0:

        color_crecimiento = "success"

    else:

        color_crecimiento = "danger"

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        kpi_card(
            label="Ventas acumuladas",
            value=format_millions(
                metricas["ventas"]
            ),
            detail=(
                f"{metricas['dias']} días "
                "con registros"
            ),
            icon="sales",
            accent=True
        )

    with c2:

        kpi_card(
            label="Crecimiento AA",
            value=format_percentage(
                crecimiento
            ),
            icon="forecast",
            delta=(
                "Cobertura: "
                + format_percentage(
                    metricas["cobertura_aa"], 1
                )
            ),
            delta_type=color_crecimiento
        )

    with c3:

        kpi_card(
            label="Promedio diario",
            value=format_number(
                metricas["promedio_diario"]
            ),
            detail="Volumen por día",
            icon="calendar"
        )

    with c4:

        kpi_card(
            label="Registros con promoción",
            value=format_percentage(
                metricas["promo_pct"]
            ),
            detail=(
                format_number(
                    metricas["registros_promo"]
                )
                + " registros"
            ),
            icon="target",
            accent=True
        )


# ==================================================
# 6. EVOLUCION MENSUAL
# ==================================================

def render_monthly_sales(datos):

    mensual = (
        datos.groupby(
            ["Anio", "Mes"],
            as_index=False
        )["sales"]
        .sum()
        .sort_values(["Anio", "Mes"])
    )

    with st.container(border=True):

        section_header(
            "Evolución mensual de ventas",
            "Comparación comercial por año",
            icon="forecast"
        )

        fig = go.Figure()

        anios = sorted(
            mensual["Anio"].unique()
        )

        for i, anio in enumerate(anios):

            tabla = mensual[
                mensual["Anio"] == anio
            ].set_index("Mes").reindex(
                range(1, 13)
            )

            color = CHART_PALETTE[
                i % len(CHART_PALETTE)
            ]

            fig.add_trace(
                go.Scatter(
                    x=list(range(1, 13)),
                    y=tabla["sales"],
                    name=str(anio),
                    mode="lines+markers",
                    connectgaps=False,
                    line=dict(
                        color=color,
                        width=3
                    ),
                    marker=dict(size=6),
                    hovertemplate=(
                        "Ventas: %{y:,.0f}"
                        "<extra></extra>"
                    )
                )
            )

        style_chart(
            fig,
            height=310
        )

        fig.update_xaxes(
            tickmode="array",
            tickvals=list(range(1, 13)),
            ticktext=list(
                MESES_CORTOS.values()
            )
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

        st.caption(
            "Los meses parciales muestran "
            "únicamente las ventas disponibles."
        )

        cobertura = (
            datos.assign(
                Periodo=datos["date"].dt.to_period("M")
            )
            .groupby("Periodo")["date"]
            .nunique()
        )

        parciales = [
            f"{MESES[periodo.month]} {periodo.year}"
            f" ({dias}/{periodo.days_in_month} días)"
            for periodo, dias in cobertura.items()
            if dias < periodo.days_in_month
        ]

        if parciales:

            st.info(
                "Meses con cobertura parcial: "
                + ", ".join(parciales)
                + ". Pueden corresponder a límites "
                "del histórico, filtros aplicados "
                "o fechas sin registros. Interpretar "
                "con cautela las comparaciones "
                "de ventas mensuales."
            )


# ==================================================
# 7. MIX DE VENTAS POR FAMILIA
# ==================================================

def render_family_mix(datos):

    tabla = (
        datos.groupby(
            "family",
            as_index=False
        )["sales"]
        .sum()
        .sort_values(
            "sales",
            ascending=False
        )
    )

    tabla["Familia"] = (
        tabla["family"]
        .apply(nombre_familia)
    )

    with st.container(border=True):

        section_header(
            "Mix de ventas por familia",
            "Participación sobre el volumen total",
            icon="layers"
        )

        if tabla["sales"].sum() <= 0:

            st.info(
                "No existen ventas positivas "
                "en la selección."
            )

            return

        fig = go.Figure(
            go.Pie(
                labels=tabla["Familia"],
                values=tabla["sales"],
                hole=0.68,
                sort=False,
                marker=dict(
                    colors=CHART_PALETTE,
                    line=dict(
                        color="#FFFFFF",
                        width=2
                    )
                ),
                textinfo="percent",
                hovertemplate=(
                    "%{label}<br>"
                    "Ventas: %{value:,.0f}<br>"
                    "Participación: %{percent}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=310
        )

        fig.add_annotation(
            text=(
                "<b>"
                + format_millions(
                    tabla["sales"].sum()
                )
                + "</b>"
            ),
            x=0.5,
            y=0.5,
            font=dict(
                size=22,
                color=COLORS["text"]
            ),
            showarrow=False
        )

        fig.update_layout(
            legend=dict(
                orientation="h",
                y=-0.12,
                x=0.5,
                xanchor="center"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ==================================================
# 8. RANKING DE SUCURSALES
# ==================================================

def render_store_ranking(datos):

    tabla = (
        datos.groupby(
            "store_nbr",
            as_index=False
        )["sales"]
        .sum()
        .sort_values(
            "sales",
            ascending=True
        )
    )

    tabla["Sucursal"] = (
        "Sucursal "
        + tabla["store_nbr"].astype(str)
    )

    with st.container(border=True):

        section_header(
            "Ranking de sucursales",
            "Ordenamiento por volumen de ventas",
            icon="store"
        )

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=tabla["sales"],
                y=tabla["Sucursal"],
                orientation="h",
                marker_color=[
                    COLORS["primary"]
                    if i == len(tabla) - 1
                    else COLORS["steel"]
                    for i in range(len(tabla))
                ],
                text=[
                    format_millions(valor)
                    for valor in tabla["sales"]
                ],
                textposition="auto",
                hovertemplate=(
                    "%{y}<br>"
                    "Ventas: %{x:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=330,
            showlegend=False
        )

        fig.update_xaxes(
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
# 9. MAPA DE CALOR COMERCIAL
# ==================================================

def render_heatmap(datos):

    matriz = datos.pivot_table(
        index="store_nbr",
        columns="Mes",
        values="sales",
        aggfunc="sum"
    )

    matriz = matriz.reindex(
        columns=range(1, 13)
    )

    with st.container(border=True):

        section_header(
            "Mapa de calor comercial",
            "Ventas acumuladas por mes y sucursal",
            icon="sales"
        )

        fig = go.Figure(
            go.Heatmap(
                z=matriz.to_numpy(),

                x=[
                    MESES_CORTOS[mes]
                    for mes in matriz.columns
                ],

                y=[
                    f"Sucursal {s}"
                    for s in matriz.index
                ],

                colorscale=[
                    [0, "#EAF2FF"],
                    [0.25, "#A8C8E5"],
                    [0.5, "#699AC8"],
                    [0.75, "#0057D9"],
                    [1, "#0B1F35"]
                ],

                xgap=3,

                ygap=3,

                colorbar=dict(
                    title="Ventas",
                    thickness=12
                ),

                hoverongaps=False,

                hovertemplate=(
                    "%{y}<br>"
                    "Mes: %{x}<br>"
                    "Ventas: %{z:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=330,
            showlegend=False
        )

        fig.update_xaxes(
            side="top"
        )

        fig.update_yaxes(
            showgrid=False,
            autorange="reversed"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "Si seleccionas varios años, "
            "las ventas del mismo mes se acumulan. "
            "Los espacios vacíos indican ausencia de datos."
        )


# ==================================================
# 10. COMPARATIVO INTERANUAL
# ==================================================

def render_yoy(metricas):

    comparativo = metricas["comparativo"]

    with st.container(border=True):

        section_header(
            "Comparativo interanual",
            "Ventas actuales vs. mismo periodo del año anterior",
            icon="forecast"
        )

        if comparativo.empty:

            st.info(
                "No existe información comparable "
                "del año anterior."
            )

            return

        mensual = comparativo.copy()

        mensual["Periodo"] = (
            mensual["date"]
            .dt.to_period("M")
            .astype(str)
        )

        mensual = (
            mensual.groupby(
                "Periodo",
                as_index=False
            )[
                [
                    "Ventas_Actual",
                    "Ventas_AA"
                ]
            ]
            .sum()
            .sort_values("Periodo")
        )

        mensual["Crecimiento"] = np.where(
            mensual["Ventas_AA"] > 0,
            (
                mensual["Ventas_Actual"]
                / mensual["Ventas_AA"].replace(
                    0, np.nan
                )
                - 1
            ) * 100,
            np.nan
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Ventas actuales comparables",
            format_millions(
                metricas[
                    "ventas_actual_comparable"
                ]
            )
        )

        c2.metric(
            "Ventas año anterior",
            format_millions(
                metricas["ventas_aa"]
            )
        )

        c3.metric(
            "Crecimiento",
            format_percentage(
                metricas["crecimiento_aa"]
            )
        )

        c4.metric(
            "Cobertura comparable",
            format_percentage(
                metricas["cobertura_aa"]
            )
        )

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=mensual["Periodo"],
                y=mensual["Ventas_AA"],
                name="Año anterior",
                marker_color=COLORS["steel_light"]
            )
        )

        fig.add_trace(
            go.Bar(
                x=mensual["Periodo"],
                y=mensual["Ventas_Actual"],
                name="Periodo actual",
                marker_color=COLORS["primary"]
            )
        )

        style_chart(
            fig,
            height=300
        )

        fig.update_layout(
            barmode="group",
            bargap=0.25
        )

        fig.update_xaxes(
            type="category"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        if metricas["cobertura_aa"] < 100:

            st.caption(
                "El crecimiento se calcula solo "
                "sobre registros con fecha, sucursal "
                "y familia equivalentes en ambos "
                "periodos."
            )

        st.caption(
            "El 29 de febrero se excluye "
            "de las comparaciones interanuales."
        )


# ==================================================
# 11. TABLA RESUMEN COMERCIAL
# ==================================================

def render_commercial_table(datos):

    tabla = (
        datos.groupby(
            ["store_nbr", "family"],
            as_index=False
        )
        .agg(
            Ventas=("sales", "sum"),
            Registros=("sales", "size"),
            Dias=("date", "nunique"),
            Registros_Promo=(
                "onpromotion",
                lambda x: (x > 0).sum()
            )
        )
    )

    tabla["Promedio_Diario"] = (
        tabla["Ventas"]
        / tabla["Dias"]
    )

    tabla["Participacion_Pct"] = (
        tabla["Ventas"]
        / tabla["Ventas"].sum()
        * 100
        if tabla["Ventas"].sum() > 0
        else np.nan
    )

    tabla["Promocion_Pct"] = (
        tabla["Registros_Promo"]
        / tabla["Registros"]
        * 100
    )

    tabla["family"] = (
        tabla["family"]
        .apply(nombre_familia)
    )

    tabla = tabla.rename(columns={
        "store_nbr": "Sucursal",
        "family": "Familia"
    })

    tabla = tabla.sort_values(
        "Ventas",
        ascending=False
    )

    with st.container(border=True):

        section_header(
            "Detalle comercial",
            "Indicadores por sucursal y familia",
            icon="database"
        )

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True,
            height=350,
            column_config={

                "Ventas":
                    st.column_config.NumberColumn(
                        "Ventas",
                        format="localized"
                    ),

                "Promedio_Diario":
                    st.column_config.NumberColumn(
                        "Promedio diario",
                        format="localized"
                    ),

                "Participacion_Pct":
                    st.column_config.NumberColumn(
                        "Participación (%)",
                        format="%.2f"
                    ),

                "Promocion_Pct":
                    st.column_config.NumberColumn(
                        "Registros con promo (%)",
                        format="%.2f"
                    )
            }
        )

        c1, c2 = st.columns(2)

        with c1:

            st.download_button(
                "Descargar resumen comercial",
                data=dataframe_to_csv(tabla),
                file_name="resumen_comercial.csv",
                mime="text/csv",
                icon=":material/download:",
                use_container_width=True
            )

        with c2:

            st.download_button(
                "Descargar datos históricos filtrados",
                data=dataframe_to_csv(datos),
                file_name="ventas_historicas.csv",
                mime="text/csv",
                icon=":material/download:",
                use_container_width=True
            )


# ==================================================
# 12. PAGINA PRINCIPAL
# ==================================================

def render():

    page_header(
        "Análisis de ventas",
        "Inteligencia comercial histórica",
        icon="sales"
    )

    historico = load_historical_sales()

    st.caption(
        f"{format_number(len(historico))} registros "
        f"| {historico['store_nbr'].nunique()} sucursales "
        f"| {historico['family'].nunique()} familias "
        f"| {historico['date'].min():%d/%m/%Y} "
        f"al {historico['date'].max():%d/%m/%Y}"
    )

    datos = render_filters(historico)

    if datos.empty:

        st.warning(
            "No existen registros para "
            "los filtros seleccionados."
        )

        return

    metricas = calcular_indicadores(
        datos,
        historico
    )

    render_kpis(metricas)

    c1, c2 = st.columns([1.7, 1])

    with c1:

        render_monthly_sales(datos)

    with c2:

        render_family_mix(datos)

    c3, c4 = st.columns([1, 1.5])

    with c3:

        render_store_ranking(datos)

    with c4:

        render_heatmap(datos)

    render_yoy(metricas)

    render_commercial_table(datos)

    st.caption(
        "Fuente: Corporación Favorita. "
        "Universo comercial limitado a las "
        "sucursales y familias seleccionadas "
        "durante la preparación del modelo."
    )