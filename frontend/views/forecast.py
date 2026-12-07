import time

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
    format_percentage
)

from components.data_loader import (
    load_processed_dataset,
    load_feature_schema,
    dataframe_to_csv
)

from components.api_client import (
    predict_sales,
    APIError
)


# ==================================================
# 1. CONFIGURACION COMERCIAL
# ==================================================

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
# 2. SELECCION DE REGISTROS HISTORICOS
# ==================================================

def render_selection():

    with st.container(border=True):

        section_header(
            "Configurar predicción",
            "Selecciona una serie comercial histórica",
            icon="forecast"
        )

        c0, c1, c2, c3 = st.columns(
            [1.2, 1.2, 0.9, 1.4]
        )

        with c0:

            periodo = st.selectbox(
                "Conjunto de datos",
                options=["monitoring", "test"],
                format_func=lambda x: {
                    "monitoring": "Monitoreo",
                    "test": "Prueba final"
                }[x],
                key="forecast_dataset"
            )

        datos = load_processed_dataset(
            periodo
        )

        fechas = sorted(
            datos["date"].dt.date.unique()
        )

        with c1:

            fecha = st.selectbox(
                "Fecha de predicción",
                options=fechas,
                index=len(fechas) - 1,
                format_func=lambda x:
                    x.strftime("%d/%m/%Y"),
                key=f"forecast_date_{periodo}"
            )

        datos_fecha = datos[
            datos["date"].dt.date == fecha
        ]

        sucursales = sorted(
            datos_fecha["store_nbr"]
            .unique().tolist()
        )

        with c2:

            sucursal = st.selectbox(
                "Sucursal",
                options=sucursales,
                key="forecast_store"
            )

        datos_sucursal = datos_fecha[
            datos_fecha["store_nbr"] == sucursal
        ]

        familias = sorted(
            datos_sucursal["family"]
            .unique().tolist()
        )

        with c3:

            familia = st.selectbox(
                "Familia",
                options=familias,
                format_func=nombre_familia,
                key="forecast_family"
            )

    registro = datos_sucursal[
        datos_sucursal["family"] == familia
    ]

    if len(registro) != 1:

        raise ValueError(
            "La seleccion debe identificar "
            "exactamente un registro."
        )

    seleccion = {
        "periodo": periodo,
        "fecha": str(fecha),
        "sucursal": int(sucursal),
        "familia": familia
    }

    return registro.iloc[0], seleccion, datos


# ==================================================
# 3. PREPARACION DE LOS PREDICTORES
# ==================================================

def prepare_features(registro):

    schema = load_feature_schema()

    features = schema["features"]

    faltantes = [
        variable
        for variable in features
        if variable not in registro.index
    ]

    if faltantes:

        raise ValueError(
            f"Predictores faltantes: {faltantes}"
        )

    resultado = {
        variable: registro[variable]
        for variable in features
    }

    if len(resultado) != 42:

        raise ValueError(
            "El modelo requiere 42 predictores."
        )

    return resultado


# ==================================================
# 4. EJECUCION DE INFERENCIA
# ==================================================

def ejecutar_inferencia(features):

    inicio = time.perf_counter()

    respuesta = predict_sales(features)

    latencia_ms = (
        time.perf_counter() - inicio
    ) * 1000

    prediccion = float(
        respuesta["prediction"]["predicted_sales"]
    )

    if not np.isfinite(prediccion):

        raise ValueError(
            "La prediccion no es finita."
        )

    if prediccion < 0:

        raise ValueError(
            "La API devolvio una venta negativa."
        )

    return {
        "prediccion": prediccion,
        "latencia_ms": latencia_ms,
        "model_version": respuesta.get(
            "model_version", "N/D"
        ),
        "run_id": respuesta.get(
            "run_id", "N/D"
        ),
        "pod_name": respuesta.get(
            "pod_name", "N/D"
        )
    }


# ==================================================
# 5. INDICADORES PREDICTIVOS
# ==================================================

def render_prediction_kpis(resultado, venta_real):

    prediccion = resultado["prediccion"]

    desviacion = prediccion - venta_real

    desviacion_pct = (
        desviacion / venta_real * 100
        if venta_real > 0
        else np.nan
    )

    error_absoluto = abs(desviacion)

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        kpi_card(
            label="Venta predicha",
            value=format_number(
                prediccion, 2
            ),
            detail="Resultado de la API",
            icon="forecast",
            accent=True
        )

    with c2:

        kpi_card(
            label="Venta real",
            value=format_number(
                venta_real, 2
            ),
            detail="Registro histórico",
            icon="sales"
        )

    with c3:

        kpi_card(
            label="Desviación predictiva",
            value=format_percentage(
                desviacion_pct
            ),
            detail=(
                "Error absoluto: "
                + format_number(
                    error_absoluto, 2
                )
            ),
            icon="target"
        )

    with c4:

        kpi_card(
            label="Tiempo de respuesta",
            value=(
                format_number(
                    resultado["latencia_ms"],
                    1
                )
                + " ms"
            ),
            detail="Latencia HTTP observada",
            icon="server",
            accent=True
        )

    if venta_real == 0:

        st.caption(
            "La desviación porcentual no es "
            "evaluable cuando la venta real es cero."
        )


# ==================================================
# 6. COMPARACION REAL VS PREDICCION
# ==================================================

def render_comparison(resultado, venta_real):

    with st.container(border=True):

        section_header(
            "Ventas reales vs. predicción",
            "Comparación del registro seleccionado",
            icon="sales"
        )

        valores = [
            venta_real,
            resultado["prediccion"]
        ]

        fig = go.Figure(
            go.Bar(
                x=valores,

                y=[
                    "Venta real",
                    "Venta predicha"
                ],

                orientation="h",

                marker_color=[
                    COLORS["primary"],
                    COLORS["steel"]
                ],

                text=[
                    format_number(v, 2)
                    for v in valores
                ],

                textposition="auto",

                hovertemplate=(
                    "%{y}: %{x:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=245,
            showlegend=False
        )

        fig.update_xaxes(
            title_text="Volumen de ventas",
            rangemode="tozero"
        )

        fig.update_yaxes(
            autorange="reversed",
            showgrid=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ==================================================
# 7. TRAZABILIDAD DEL MODELO
# ==================================================

def render_traceability(resultado):

    with st.container(border=True):

        section_header(
            "Trazabilidad de inferencia",
            "Información devuelta por FastAPI",
            icon="layers"
        )

        status_box(
            "Inferencia ejecutada correctamente",
            "NORMAL"
        )

        st.markdown(
            "**Versión del modelo:** "
            + str(resultado["model_version"])
        )

        st.markdown(
            "**Horizonte predictivo:** 1 día"
        )

        st.markdown(
            "**Variables predictoras:** 42"
        )

        st.markdown(
            "**Pod de Kubernetes:**"
        )

        st.code(
            str(resultado["pod_name"]),
            language=None
        )

        with st.expander(
            "Consultar identificador MLflow"
        ):

            st.code(
                str(resultado["run_id"]),
                language=None
            )


# ==================================================
# 8. CONTEXTO HISTORICO DE LA SERIE
# ==================================================

def render_historical_context(
    datos,
    seleccion,
    resultado=None
):

    fecha = pd.Timestamp(
        seleccion["fecha"]
    )

    inicio = fecha - pd.Timedelta(
        days=30
    )

    serie = datos[
        (datos["store_nbr"] ==
            seleccion["sucursal"])
        &
        (datos["family"] ==
            seleccion["familia"])
        &
        (datos["date"] >= inicio)
        &
        (datos["date"] <= fecha)
    ].sort_values("date")

    with st.container(border=True):

        section_header(
            "Contexto histórico de ventas",
            "Hasta 30 días previos a la fecha seleccionada",
            icon="forecast"
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=serie["date"],
                y=serie["sales"],
                name="Venta real",
                mode="lines+markers",
                line=dict(
                    color=COLORS["primary"],
                    width=2.5
                ),
                marker=dict(size=5),
                fill="tozeroy",
                fillcolor="rgba(0,87,217,0.06)"
            )
        )

        if resultado is not None:

            fig.add_trace(
                go.Scatter(
                    x=[fecha],
                    y=[resultado["prediccion"]],
                    name="Predicción API",
                    mode="markers",
                    marker=dict(
                        color=COLORS["steel"],
                        size=14,
                        symbol="diamond",
                        line=dict(
                            color="#FFFFFF",
                            width=2
                        )
                    )
                )
            )

        style_chart(
            fig,
            height=285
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

        st.caption(
            "La serie se limita al conjunto de "
            "datos seleccionado."
        )


# ==================================================
# 9. SIMULACION PROMOCIONAL
# ==================================================

def render_promotion_simulation(
    features,
    resultado_base,
    seleccion_id,
    datos
):

    with st.container(border=True):

        section_header(
            "Simulación de escenarios promocionales",
            "Análisis de sensibilidad del modelo",
            icon="target"
        )

        st.caption(
            "Se modifica únicamente la variable "
            "onpromotion. Los demás predictores "
            "permanecen constantes."
        )

        promocion_original = int(
            features["onpromotion"]
        )

        maximo_observado = int(
            datos["onpromotion"].max()
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Productos en promoción",
            format_number(
                promocion_original
            )
        )

        c2.metric(
            "Predicción base",
            format_number(
                resultado_base["prediccion"],
                2
            )
        )

        c3.metric(
            "Máximo observado",
            format_number(
                maximo_observado
            )
        )

        nueva_promocion = st.number_input(
            "Cantidad simulada de productos en promoción",
            min_value=0,
            max_value=max(
                maximo_observado,
                promocion_original,
                1
            ),
            value=promocion_original,
            step=1,
            key=f"promo_{seleccion_id}"
        )

        simulacion_key = (
            f"sim_{seleccion_id}"
        )

        if st.button(
            "Simular escenario promocional",
            icon=":material/analytics:",
            type="primary",
            use_container_width=True
        ):

            escenario = features.copy()

            escenario["onpromotion"] = int(
                nueva_promocion
            )

            try:

                with st.spinner(
                    "Consultando modelo predictivo..."
                ):

                    resultado = ejecutar_inferencia(
                        escenario
                    )

                st.session_state[simulacion_key] = {
                    "promocion":
                        int(nueva_promocion),
                    "resultado": resultado
                }

            except (APIError, ValueError, KeyError) as error:

                st.session_state.pop(
                    simulacion_key,
                    None
                )

                st.error(str(error))

        simulacion = st.session_state.get(
            simulacion_key
        )

        if simulacion is None:

            return

        if simulacion["promocion"] != int(
            nueva_promocion
        ):

            st.info(
                "Ejecuta la simulación para "
                "actualizar el resultado."
            )

            return

        resultado_simulado = (
            simulacion["resultado"]
        )

        if (
            str(resultado_simulado["model_version"])
            != str(resultado_base["model_version"])
            or
            resultado_simulado["run_id"]
            != resultado_base["run_id"]
        ):

            st.warning(
                "La versión del modelo cambió. "
                "Ejecuta nuevamente la predicción base."
            )

            return

        base = resultado_base["prediccion"]

        simulado = resultado_simulado[
            "prediccion"
        ]

        diferencia = simulado - base

        variacion = (
            diferencia / base * 100
            if base > 0
            else np.nan
        )

        c4, c5, c6 = st.columns(3)

        c4.metric(
            "Predicción simulada",
            format_number(simulado, 2)
        )

        c5.metric(
            "Variación de volumen",
            format_number(diferencia, 2)
        )

        c6.metric(
            "Variación estimada",
            format_percentage(variacion),
            delta_color="off"
        )

        fig = go.Figure(
            go.Bar(
                x=[
                    "Escenario base",
                    "Escenario simulado"
                ],

                y=[
                    base,
                    simulado
                ],

                marker_color=[
                    COLORS["steel"],
                    COLORS["primary"]
                ],

                text=[
                    format_number(base, 2),
                    format_number(simulado, 2)
                ],

                textposition="auto"
            )
        )

        style_chart(
            fig,
            height=260,
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "Pod que atendió la simulación: "
            + str(resultado_simulado["pod_name"])
        )

        st.info(
            "Este resultado representa una simulación "
            "de sensibilidad del modelo. No demuestra "
            "que una promoción cause un incremento "
            "o una disminución de ventas."
        )


# ==================================================
# 10. VARIABLES Y EXPORTACION
# ==================================================

def render_features(
    features,
    seleccion,
    resultado,
    venta_real
):

    with st.expander(
        "Consultar las 42 variables predictoras"
    ):

        tabla = pd.DataFrame({
            "Variable": list(features.keys()),
            "Valor": [
                str(valor)
                for valor in features.values()
            ]
        })

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Descargar variables predictoras",
            data=dataframe_to_csv(tabla),
            file_name="variables_prediccion.csv",
            mime="text/csv",
            icon=":material/download:"
        )

    if resultado is not None:

        exportacion = pd.DataFrame([{
            **seleccion,
            "venta_real": venta_real,
            **resultado
        }])

        st.download_button(
            "Descargar resultado de predicción",
            data=dataframe_to_csv(exportacion),
            file_name="resultado_prediccion.csv",
            mime="text/csv",
            icon=":material/download:"
        )

# ==================================================
# EXPLICABILIDAD DEL MODELO
# ==================================================

def render_model_explainability():

    from components.data_loader import (
        load_metric
    )

    with st.container(border=True):

        section_header(
            "Explicabilidad del modelo",
            "Importancia global de los predictores",
            icon="layers"
        )

        tabla = load_metric(
            "74_importancia_predictores.csv"
        ).copy()

        tabla["Variable"] = (
            tabla["Variable"]
            .str.replace(
                "numeric__", "",
                regex=False
            )
            .str.replace(
                "categorical__", "",
                regex=False
            )
        )

        promociones = tabla[
            tabla["Variable"] == "onpromotion"
        ]

        top2 = (
            tabla.nlargest(
                2, "Importancia_Pct"
            )["Importancia_Pct"].sum()
        )

        top7 = (
            tabla.nlargest(
                7, "Importancia_Pct"
            )["Importancia_Pct"].sum()
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Importancia TOP 2",
            format_percentage(top2)
        )

        c2.metric(
            "Importancia TOP 7",
            format_percentage(top7)
        )

        if not promociones.empty:

            importancia_promo = float(
                promociones[
                    "Importancia_Pct"
                ].iloc[0]
            )

            ranking_promo = int(
                promociones["Ranking"].iloc[0]
            )

            c3.metric(
                "Importancia promocional",
                format_percentage(
                    importancia_promo, 4
                )
            )

            c4.metric(
                "Ranking promocional",
                ranking_promo
            )

        grafico = tabla.head(15).copy()

        if (
            not promociones.empty
            and "onpromotion"
            not in grafico["Variable"].values
        ):

            grafico = pd.concat(
                [grafico, promociones],
                ignore_index=True
            )

        grafico = grafico.sort_values(
            "Importancia_Pct"
        )

        fig = go.Figure(

            go.Bar(

                x=grafico["Importancia_Pct"],

                y=grafico["Variable"],

                orientation="h",

                marker_color=[
                    COLORS["warning"]
                    if v == "onpromotion"
                    else COLORS["primary"]
                    for v in grafico["Variable"]
                ],

                text=[
                    format_percentage(v, 3)
                    for v in grafico[
                        "Importancia_Pct"
                    ]
                ],

                textposition="outside",

                cliponaxis=False,

                hovertemplate=(
                    "%{y}<br>"
                    "Importancia: %{x:.4f}%"
                    "<extra></extra>"
                )
            )
        )

        style_chart(
            fig,
            height=440,
            showlegend=False
        )

        fig.update_xaxes(
            title_text="Importancia (%)",
            range=[
                0,
                grafico["Importancia_Pct"].max()
                * 1.22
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

        st.info(
            "El modelo presenta una fuerte dependencia "
            "de las variables historicas de ventas. "
            "La importancia interna de los predictores "
            "no representa un efecto causal."
        )

        with st.expander(
            "Consultar ranking completo"
        ):

            st.dataframe(
                tabla,
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                "Descargar importancia de variables",
                data=dataframe_to_csv(tabla),
                file_name="importancia_predictores.csv",
                mime="text/csv",
                icon=":material/download:"
            )

# ==================================================
# CURVA DE SENSIBILIDAD PROMOCIONAL
# ==================================================

def render_sensitivity_curve(
    features,
    resultado_base,
    seleccion_id,
    datos
):

    with st.container(border=True):

        section_header(
            "Curva de sensibilidad promocional",
            "Respuesta del modelo ante diferentes escenarios",
            icon="forecast"
        )

        original = int(
            features["onpromotion"]
        )

        serie = datos[
            (datos["store_nbr"] ==
                features["store_nbr"])
            &
            (datos["family"] ==
                features["family"])
        ]

        maximo = max(
            original,
            int(serie["onpromotion"].max())
        )

        cantidades = sorted(
            set(
                np.linspace(
                    0,
                    maximo,
                    15
                ).round().astype(int).tolist()
                + [original]
            )
        )

        st.caption(
            f"Promociones originales: {original} | "
            f"Maximo observado en la serie: {maximo} | "
            f"Escenarios a evaluar: {len(cantidades)}"
        )

        curva_key = (
            f"curva_{seleccion_id}"
        )

        if st.button(
            "Generar curva de sensibilidad",
            icon=":material/analytics:",
            type="primary",
            use_container_width=True
        ):

            resultados = []

            st.session_state.pop(
                curva_key, None
            )

            barra = st.progress(0.0)

            try:

                for i, cantidad in enumerate(
                    cantidades
                ):

                    escenario = features.copy()

                    escenario["onpromotion"] = (
                        int(cantidad)
                    )

                    respuesta = ejecutar_inferencia(
                        escenario
                    )

                    if (
                        str(respuesta["model_version"])
                        != str(
                            resultado_base["model_version"]
                        )
                        or respuesta["run_id"]
                        != resultado_base["run_id"]
                    ):

                        raise ValueError(
                            "La version del modelo "
                            "cambio durante la simulacion."
                        )

                    resultados.append({

                        "Promociones":
                            int(cantidad),

                        "Venta_Predicha":
                            respuesta["prediccion"],

                        "Latencia_ms":
                            respuesta["latencia_ms"],

                        "Version_Modelo":
                            respuesta["model_version"],

                        "Run_ID":
                            respuesta["run_id"],

                        "Pod":
                            respuesta["pod_name"]
                    })

                    barra.progress(
                        (i + 1) / len(cantidades)
                    )

                st.session_state[curva_key] = (
                    pd.DataFrame(resultados)
                )

            except (
                APIError,
                ValueError,
                KeyError
            ) as error:

                st.error(str(error))

            finally:

                barra.empty()

        tabla = st.session_state.get(
            curva_key
        )

        if tabla is None:

            st.caption(
                "Presiona el boton para evaluar "
                "la respuesta del modelo."
            )

            return

        if (
            not tabla["Version_Modelo"]
            .astype(str)
            .eq(
                str(
                    resultado_base["model_version"]
                )
            ).all()

            or not tabla["Run_ID"].eq(
                resultado_base["run_id"]
            ).all()
        ):

            st.warning(
                "Genera nuevamente la curva "
                "para la version actual."
            )

            return

        tabla = tabla.copy()

        base = resultado_base["prediccion"]

        tabla["Variacion_Pct"] = (

            (
                tabla["Venta_Predicha"]
                / base - 1
            ) * 100

            if base > 0

            else np.nan
        )

        minimo = tabla["Venta_Predicha"].min()

        maximo_pred = tabla[
            "Venta_Predicha"
        ].max()

        amplitud_pct = (

            (maximo_pred - minimo)
            / base * 100

            if base > 0

            else np.nan
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Prediccion minima",
            format_number(minimo, 2)
        )

        c2.metric(
            "Prediccion maxima",
            format_number(maximo_pred, 2)
        )

        c3.metric(
            "Amplitud relativa",
            format_percentage(
                amplitud_pct, 4
            )
        )

        fig = go.Figure()

        fig.add_trace(

            go.Scatter(

                x=tabla["Promociones"],

                y=tabla["Venta_Predicha"],

                mode="lines+markers",

                name="Escenarios evaluados",

                line=dict(
                    color=COLORS["primary"],
                    width=2.5,
                    dash="dot"
                ),

                marker=dict(size=7),

                hovertemplate=(
                    "Promociones: %{x}<br>"
                    "Prediccion: %{y:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        fig.add_hline(

            y=base,

            line_dash="dash",

            line_color=COLORS["steel"],

            annotation_text="Prediccion base"
        )

        fig.add_vline(

            x=original,

            line_dash="dash",

            line_color=COLORS["warning"],

            annotation_text="Promocion original"
        )

        style_chart(
            fig,
            height=330,
            showlegend=False
        )

        fig.update_xaxes(
            title_text="Productos en promocion"
        )

        fig.update_yaxes(
            title_text="Volumen predicho",
            autorange=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        if np.isclose(
            minimo,
            maximo_pred,
            rtol=0,
            atol=0.005
        ):

            status_box(
                "Sin variacion apreciable "
                "en los escenarios evaluados.",
                "NO EVALUABLE"
            )

        else:

            st.info(
                "La amplitud muestra la diferencia "
                "entre las predicciones extrema "
                "minima y maxima respecto al "
                "escenario original."
            )

        st.caption(
            "El eje vertical utiliza una escala "
            "automatica para visualizar diferencias "
            "pequenas. Los puntos representan "
            "consultas reales a la API. "
            "Las lineas son guias visuales."
        )

        st.caption(
            "Simulacion de sensibilidad, "
            "no estimacion causal del efecto "
            "de las promociones."
        )

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Descargar escenarios evaluados",
            data=dataframe_to_csv(tabla),
            file_name="sensibilidad_promocional.csv",
            mime="text/csv",
            icon=":material/download:"
        )

# ==================================================
# 11. PAGINA PRINCIPAL
# ==================================================

def render(api_status):

    page_header(
        "Predicción de ventas",
        "Servicio de inferencia predictiva",
        icon="forecast"
    )

    st.caption(
        "Predicción de un día mediante el modelo "
        "desplegado en FastAPI y Kubernetes."
    )

    if not api_status["available"]:

        status_box(
            "API no disponible. Verifica el servicio.",
            "CRITICO"
        )

        return

    registro, seleccion, datos = (
        render_selection()
    )

    features = prepare_features(
        registro
    )

    venta_real = float(
        registro["sales"]
    )

    seleccion_id = (
        f"{seleccion['periodo']}_"
        f"{seleccion['fecha']}_"
        f"{seleccion['sucursal']}_"
        f"{seleccion['familia']}"
    )

    resultado_key = (
        f"prediction_{seleccion_id}"
    )

    if st.button(
        "Ejecutar predicción",
        icon=":material/play_arrow:",
        type="primary",
        use_container_width=True
    ):

        try:

            with st.spinner(
                "Ejecutando inferencia en Kubernetes..."
            ):

                resultado = ejecutar_inferencia(
                    features
                )

            st.session_state[resultado_key] = (
                resultado
            )

            st.session_state.pop(
                f"sim_{seleccion_id}",
                None
            )

        except (APIError, ValueError, KeyError) as error:

            st.session_state.pop(
                resultado_key,
                None
            )

            st.error(
                f"Error de inferencia: {error}"
            )

    resultado = st.session_state.get(
        resultado_key
    )

    if resultado is None:

        st.info(
            "Selecciona una fecha, sucursal y familia. "
            "Luego presiona Ejecutar predicción."
        )

    else:

        version_actual = api_status[
            "model"
        ].get("version")

        run_actual = api_status[
            "model"
        ].get("run_id")

        if (
            str(resultado["model_version"])
            != str(version_actual)
            or resultado["run_id"] != run_actual
        ):

            st.warning(
                "El resultado corresponde a otra "
                "versión del modelo. Ejecuta una "
                "nueva predicción."
            )

            resultado = None

    if resultado is not None:

        render_prediction_kpis(
            resultado,
            venta_real
        )

        c1, c2 = st.columns([1.6, 1])

        with c1:

            render_comparison(
                resultado,
                venta_real
            )

        with c2:

            render_traceability(
                resultado
            )

    render_historical_context(
        datos,
        seleccion,
        resultado
    )

    if resultado is not None:

        render_promotion_simulation(
            features,
            resultado,
            seleccion_id,
            datos
        )

        render_sensitivity_curve(
            features,
            resultado,
            seleccion_id,
            datos
        )

    render_model_explainability()

    render_features(
        features,
        seleccion,
        resultado,
        venta_real
    )

    st.caption(
        "Evaluación retrospectiva con información "
        "histórica de Corporación Favorita. "
        "No constituye una predicción de ventas futuras "
        "con datos nuevos."
    )