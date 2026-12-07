import json
import subprocess

from pathlib import Path
from datetime import datetime

import pandas as pd
import requests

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
    dataframe_to_csv
)


# ==================================================
# 1. CONFIGURACION DE INFRAESTRUCTURA
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

API_URL = "http://127.0.0.1:30080"

MLFLOW_URL = "http://127.0.0.1:5000"

KUBE_CONTEXT = "docker-desktop"

NAMESPACE = "sales-intelligence"

DEPLOYMENT = "sales-intelligence-api"

SERVICE = "sales-intelligence-service"

SELECTOR = "app=sales-intelligence-api"


# ==================================================
# 2. CONSULTAS HTTP
# ==================================================

def consultar_http(url):

    try:

        respuesta = requests.get(
            url,
            timeout=5
        )

        respuesta.raise_for_status()

        try:

            datos = respuesta.json()

        except ValueError:

            datos = respuesta.text

        return {
            "available": True,
            "data": datos,
            "error": None
        }

    except requests.RequestException as error:

        return {
            "available": False,
            "data": {},
            "error": str(error)
        }


# ==================================================
# 3. CONSULTAS KUBERNETES
# ==================================================

def consultar_kubernetes(argumentos):

    comando = [

        "kubectl",

        "--context",
        KUBE_CONTEXT,

        "-n",
        NAMESPACE,

        *argumentos,

        "--request-timeout=10s",

        "-o",
        "json"
    ]

    try:

        resultado = subprocess.run(

            comando,

            capture_output=True,

            text=True,

            encoding="utf-8",

            errors="replace",

            timeout=15,

            check=True
        )

        return {

            "available": True,

            "data": json.loads(
                resultado.stdout
            ),

            "error": None
        }

    except (
        FileNotFoundError,
        subprocess.SubprocessError,
        json.JSONDecodeError
    ) as error:

        detalle = (
            getattr(error, "stderr", None)
            or str(error)
        )

        return {

            "available": False,

            "data": {},

            "error": detalle
        }


# ==================================================
# 4. ESTADO ACTUAL
# ==================================================

@st.cache_data(ttl=20, show_spinner=False)
def obtener_estado_actual():

    health = consultar_http(
        API_URL + "/health"
    )

    modelo = consultar_http(
        API_URL + "/model-info"
    )

    mlflow = consultar_http(
        MLFLOW_URL + "/health"
    )

    deployment = consultar_kubernetes([
        "get",
        "deployment",
        DEPLOYMENT
    ])

    service = consultar_kubernetes([
        "get",
        "service",
        SERVICE
    ])

    pods = consultar_kubernetes([
        "get",
        "pods",
        "-l",
        SELECTOR
    ])

    return {

        "health": health,

        "modelo": modelo,

        "mlflow": mlflow,

        "deployment": deployment,

        "service": service,

        "pods": pods,

        "timestamp": (
            datetime.now()
            .astimezone()
            .isoformat(timespec="seconds")
        )
    }


# ==================================================
# 5. PROCESAMIENTO DE PODS
# ==================================================

def obtener_tabla_pods(estado):

    registros = []

    pods = estado["pods"]["data"].get(
        "items", []
    )

    for pod in pods:

        metadata = pod.get(
            "metadata", {}
        )

        spec = pod.get(
            "spec", {}
        )

        status = pod.get(
            "status", {}
        )

        contenedores = status.get(
            "containerStatuses", []
        )

        condiciones = status.get(
            "conditions", []
        )

        ready = any(

            condicion.get("type") == "Ready"

            and condicion.get("status") == "True"

            for condicion in condiciones
        )

        reinicios = sum(

            c.get("restartCount", 0)

            for c in contenedores
        )

        imagenes = ", ".join(

            c.get("image", "")

            for c in spec.get("containers", [])
        )

        registros.append({

            "Pod": metadata.get(
                "name", "N/D"
            ),

            "Estado": status.get(
                "phase", "Unknown"
            ),

            "Ready": ready,

            "Reinicios": reinicios,

            "IP": status.get(
                "podIP", "N/D"
            ),

            "Nodo": spec.get(
                "nodeName", "N/D"
            ),

            "Imagen": imagenes,

            "Creacion": metadata.get(
                "creationTimestamp", "N/D"
            )
        })

    return pd.DataFrame(

        registros,

        columns=[

            "Pod",
            "Estado",
            "Ready",
            "Reinicios",
            "IP",
            "Nodo",
            "Imagen",
            "Creacion"
        ]
    )


# ==================================================
# 6. INDICADORES PRINCIPALES
# ==================================================

def render_kpis(estado):

    health = estado["health"]["data"]

    api_ok = (

        estado["health"]["available"]

        and isinstance(health, dict)

        and health.get("status") == "healthy"

        and health.get("model_loaded") is True
    )

    mlflow_ok = estado["mlflow"][
        "available"
    ]

    deployment_ok = estado["deployment"][
        "available"
    ]

    deployment = estado["deployment"]["data"]

    deseadas = deployment.get(
        "spec", {}
    ).get("replicas", 0)

    disponibles = deployment.get(
        "status", {}
    ).get("readyReplicas", 0)

    modelo = estado["modelo"]["data"]

    if not isinstance(modelo, dict):

        modelo = {}

    version = modelo.get(
        "version", "N/D"
    )

    alias = modelo.get(
        "alias", ""
    )

    nombre_modelo = (

        f"{str(alias).capitalize()} V{version}"

        if alias

        else f"Versión {version}"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        kpi_card(
            label="FastAPI",
            value=(
                "Operativa"
                if api_ok
                else "Revisar"
            ),
            icon="server",
            delta=(
                "Modelo cargado"
                if api_ok
                else "Servicio no saludable"
            ),
            delta_type=(
                "success"
                if api_ok
                else "danger"
            ),
            accent=True
        )

    with c2:

        kpi_card(
            label="MLflow",
            value=(
                "Operativo"
                if mlflow_ok
                else "Revisar"
            ),
            icon="database",
            delta=(
                "Servicio accesible"
                if mlflow_ok
                else "Sin respuesta válida"
            ),
            delta_type=(
                "success"
                if mlflow_ok
                else "danger"
            )
        )

    with c3:

        kpi_card(
            label="Réplicas listas",
            value=(
                f"{disponibles} / {deseadas}"
                if deployment_ok
                else "N/D"
            ),
            icon="layers",
            detail="Listas / deseadas",
            accent=True
        )

    with c4:

        kpi_card(
            label="Modelo desplegado",
            value=(
                nombre_modelo
                if estado["modelo"]["available"]
                else "N/D"
            ),
            detail="Información de FastAPI",
            icon="target"
        )

    if (
        api_ok
        and mlflow_ok
        and deployment_ok
        and deseadas > 0
        and disponibles == deseadas
        and estado["service"]["available"]
        and estado["pods"]["available"]
    ):

        status_box(
            "Infraestructura consultada operativa",
            "NORMAL"
        )

    else:

        status_box(
            "Uno o más componentes requieren revisión",
            "ADVERTENCIA"
        )


# ==================================================
# 7. ARQUITECTURA DE INFERENCIA
# ==================================================

def render_architecture(estado, pods):

    with st.container(border=True):

        section_header(
            "Arquitectura de inferencia",
            "Integración de los componentes MLOps",
            icon="layers"
        )

        c1, c2, c3 = st.columns(3)

        with c1:

            st.markdown("**Streamlit**")

            status_box(
                "Frontend activo",
                "NORMAL"
            )

            st.caption("Interfaz comercial")

        with c2:

            st.markdown(
                "**Kubernetes Service**"
            )

            status_box(

                (
                    "Service localizado"
                    if estado["service"]["available"]
                    else "No disponible"
                ),

                (
                    "NORMAL"
                    if estado["service"]["available"]
                    else "ADVERTENCIA"
                )
            )

            st.caption(
                "NodePort: 30080"
            )

        with c3:

            st.markdown(
                "**MLflow Model Registry**"
            )

            status_box(

                (
                    "Servidor accesible"
                    if estado["mlflow"]["available"]
                    else "No disponible"
                ),

                (
                    "NORMAL"
                    if estado["mlflow"]["available"]
                    else "ADVERTENCIA"
                )
            )

            st.caption(
                "Registro y versionado de modelos"
            )

        st.markdown(
            """
            <div style="
                text-align:center;
                color:#0057D9;
                font-size:26px;
                padding:5px;">
                ↓
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            "**Pods de inferencia FastAPI**"
        )

        if not estado["pods"]["available"]:

            st.warning(
                "No fue posible consultar los pods."
            )

        elif pods.empty:

            st.warning(
                "No se encontraron pods."
            )

        else:

            registros = pods.to_dict(
                "records"
            )

            for inicio in range(
                0, len(registros), 3
            ):

                columnas = st.columns(3)

                for columna, pod in zip(

                    columnas,

                    registros[inicio:inicio + 3]
                ):

                    with columna:

                        with st.container(
                            border=True
                        ):

                            status_box(

                                (
                                    "Running / Ready"
                                    if pod["Ready"]
                                    and pod["Estado"] == "Running"
                                    else "Revisar pod"
                                ),

                                (
                                    "NORMAL"
                                    if pod["Ready"]
                                    and pod["Estado"] == "Running"
                                    else "ADVERTENCIA"
                                )
                            )

                            st.code(
                                pod["Pod"],
                                language=None
                            )

                            st.caption(
                                f"IP: {pod['IP']}"
                            )

                            st.caption(
                                f"Reinicios: "
                                f"{pod['Reinicios']}"
                            )

        st.caption(
            "Flujo de inferencia: Streamlit → "
            "Service de Kubernetes → FastAPI. "
            "MLflow administra el registro y "
            "versionado del modelo."
        )


# ==================================================
# 8. ESTADO DEL DEPLOYMENT
# ==================================================

def render_deployment(estado):

    with st.container(border=True):

        section_header(
            "Deployment y Service",
            "Configuración actual de Kubernetes",
            icon="server"
        )

        deployment = estado["deployment"]["data"]

        service = estado["service"]["data"]

        spec = deployment.get("spec", {})

        status = deployment.get("status", {})

        deseadas = spec.get("replicas", 0)

        listas = status.get(
            "readyReplicas", 0
        )

        disponibles = status.get(
            "availableReplicas", 0
        )

        actualizadas = status.get(
            "updatedReplicas", 0
        )

        if estado["deployment"]["available"]:

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Deseadas",
                deseadas
            )

            c2.metric(
                "Listas",
                listas
            )

            c3.metric(
                "Disponibles",
                disponibles
            )

            c4.metric(
                "Actualizadas",
                actualizadas
            )

            proporcion = (

                listas / deseadas

                if deseadas > 0

                else 0
            )

            st.progress(
                min(max(proporcion, 0), 1)
            )

        else:

            st.warning(
                "Deployment no disponible."
            )

        service_spec = service.get(
            "spec", {}
        )

        puertos = service_spec.get(
            "ports", []
        )

        imagenes = spec.get(

            "template", {}

        ).get(

            "spec", {}

        ).get(

            "containers", []
        )

        tabla = pd.DataFrame([

            {
                "Componente": "Contexto",
                "Configuracion": KUBE_CONTEXT
            },

            {
                "Componente": "Namespace",
                "Configuracion": NAMESPACE
            },

            {
                "Componente": "Deployment",
                "Configuracion": DEPLOYMENT
            },

            {
                "Componente": "Service",
                "Configuracion": SERVICE
            },

            {
                "Componente": "Tipo de Service",
                "Configuracion": (
                    service_spec.get(
                        "type", "N/D"
                    )
                )
            },

            {
                "Componente": "NodePort",
                "Configuracion": (
                    str(puertos[0].get(
                        "nodePort", "N/D"
                    ))
                    if puertos
                    else "N/D"
                )
            },

            {
                "Componente": "Puerto interno",
                "Configuracion": (
                    str(puertos[0].get(
                        "targetPort", "N/D"
                    ))
                    if puertos
                    else "N/D"
                )
            },

            {
                "Componente": "Imagen Docker",
                "Configuracion": (
                    ", ".join(
                        c.get("image", "")
                        for c in imagenes
                    )
                    or "N/D"
                )
            }
        ])

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True
        )


# ==================================================
# 9. DETALLE DE PODS
# ==================================================

def render_pods(pods):

    with st.container(border=True):

        section_header(
            "Estado individual de los pods",
            "Disponibilidad y reinicios de contenedores",
            icon="layers"
        )

        if pods.empty:

            st.info(
                "No hay información de pods."
            )

            return

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Pods encontrados",
            len(pods)
        )

        c2.metric(
            "Pods Ready",
            int(pods["Ready"].sum())
        )

        c3.metric(
            "Reinicios acumulados",
            int(pods["Reinicios"].sum())
        )

        st.dataframe(

            pods,

            hide_index=True,

            use_container_width=True,

            column_config={

                "Ready":
                    st.column_config.CheckboxColumn(
                        "Ready"
                    ),

                "Reinicios":
                    st.column_config.NumberColumn(
                        "Reinicios",
                        format="%d"
                    )
            }
        )

        st.download_button(
            "Descargar estado de los pods",
            data=dataframe_to_csv(pods),
            file_name="estado_pods.csv",
            mime="text/csv",
            icon=":material/download:"
        )

        st.caption(
            "Los reinicios corresponden a los pods "
            "actualmente existentes, no a todos "
            "los pods históricos del deployment."
        )


# ==================================================
# 10. TRAZABILIDAD DEL MODELO
# ==================================================

def render_model(estado):

    with st.container(border=True):

        section_header(
            "Trazabilidad del modelo desplegado",
            "Información proporcionada por FastAPI",
            icon="database"
        )

        if not estado["modelo"]["available"]:

            st.warning(
                "No fue posible consultar el modelo."
            )

            return

        modelo = estado["modelo"]["data"]

        if not isinstance(modelo, dict):

            st.warning(
                "Respuesta de modelo no reconocida."
            )

            return

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Versión",
            str(modelo.get("version", "N/D"))
        )

        c2.metric(
            "Alias",
            str(modelo.get("alias", "N/D"))
        )

        c3.metric(
            "Predictores",
            modelo.get("total_features", "N/D")
        )

        c4.metric(
            "Estado",
            str(modelo.get("status", "N/D"))
        )

        st.markdown(
            "**Modelo registrado:** "
            + str(
                modelo.get(
                    "model_name", "N/D"
                )
            )
        )

        st.markdown(
            "**Training Run ID:**"
        )

        st.code(
            str(modelo.get("run_id", "N/D")),
            language=None
        )

        st.markdown(
            "**Pod que respondió:**"
        )

        st.code(
            str(modelo.get("pod_name", "N/D")),
            language=None
        )

        with st.expander(
            "Consultar respuesta completa de FastAPI"
        ):

            st.json(modelo)

        c1, c2 = st.columns(2)

        with c1:

            st.link_button(
                "Abrir MLflow",
                MLFLOW_URL,
                use_container_width=True
            )

        with c2:

            st.link_button(
                "Abrir documentación Swagger",
                API_URL + "/docs",
                use_container_width=True
            )


# ==================================================
# 11. RESULTADOS HISTORICOS DE INFRAESTRUCTURA
# ==================================================

def render_historical_tests():

    st.subheader(
        "Pruebas históricas de infraestructura"
    )

    st.caption(
        "Resultados originales de las pruebas "
        "de despliegue, rendimiento y resiliencia. "
        "No representan mediciones en tiempo real."
    )

    metrics_path = ROOT / "reports" / "metrics"

    evidence_path = ROOT / "docs" / "evidencias"

    # ==============================================
    # CARGA DE EVIDENCIAS ORIGINALES
    # ==============================================

    try:

        balanceo = json.loads(

            (
                evidence_path /
                "kubernetes_load_balancing.json"
            ).read_text(encoding="utf-8-sig")

        )

        autorrecuperacion = json.loads(

            (
                evidence_path /
                "kubernetes_self_healing.json"
            ).read_text(encoding="utf-8-sig")

        )

        pods_balanceo = pd.read_csv(

            metrics_path /
            "36_balanceo_carga_pods.csv"

        )

        escalamiento = pd.read_csv(

            metrics_path /
            "40_resumen_escalamiento.csv"

        )

    except (
        FileNotFoundError,
        ValueError,
        pd.errors.ParserError
    ) as error:

        st.warning(
            "No fue posible cargar las "
            "evidencias históricas."
        )

        st.code(str(error))

        return

    # ==============================================
    # VALIDACION DE CONSISTENCIA
    # ==============================================

    inconsistencias = []

    if (
        balanceo["successful_requests"]
        + balanceo["failed_requests"]
        != balanceo["total_requests"]
    ):

        inconsistencias.append(
            "Total de solicitudes de balanceo."
        )

    if (
        pods_balanceo["Solicitudes"].sum()
        != balanceo["successful_requests"]
    ):

        inconsistencias.append(
            "Distribución de solicitudes por pod."
        )

    if (
        pods_balanceo["pod_name"].nunique()
        != balanceo["unique_pods"]
    ):

        inconsistencias.append(
            "Cantidad de pods participantes."
        )

    if (
        autorrecuperacion["successful_requests"]
        + autorrecuperacion["failed_requests"]
        != autorrecuperacion["total_requests"]
    ):

        inconsistencias.append(
            "Solicitudes de autorrecuperación."
        )

    if inconsistencias:

        st.warning(
            "Se identificaron inconsistencias "
            "en las evidencias históricas."
        )

        st.write(inconsistencias)

    # ==============================================
    # INDICADORES GENERALES
    # ==============================================

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(

        "Solicitudes evaluadas",

        format_number(
            balanceo["total_requests"]
        )
    )

    c2.metric(

        "Solicitudes exitosas",

        format_number(
            balanceo["successful_requests"]
        )
    )

    c3.metric(

        "Solicitudes fallidas",

        format_number(
            balanceo["failed_requests"]
        )
    )

    c4.metric(

        "Tasa de éxito",

        format_percentage(
            balanceo["success_rate_pct"]
        )
    )

    # ==============================================
    # BALANCEO DE CARGA
    # ==============================================

    c1, c2 = st.columns([1.5, 1])

    with c1:

        with st.container(border=True):

            section_header(
                "Balanceo de carga",
                "Distribución histórica por pod",
                icon="sales"
            )

            tabla = pods_balanceo.copy()

            tabla["Pod_Corto"] = (

                tabla["pod_name"]
                .astype(str)
                .str.split("-")
                .str[-1]
            )

            tabla["Pod_Corto"] = (
                "Pod " + tabla["Pod_Corto"]
            )

            tabla = tabla.sort_values(
                "Solicitudes"
            )

            maximo = tabla["Solicitudes"].max()

            fig = go.Figure(

                go.Bar(

                    x=tabla["Solicitudes"],

                    y=tabla["Pod_Corto"],

                    orientation="h",

                    marker_color=[

                        COLORS["primary"]

                        if valor == maximo

                        else COLORS["steel"]

                        for valor in tabla[
                            "Solicitudes"
                        ]
                    ],

                    text=[

                        f"{cantidad} ({pct:.0f}%)"

                        for cantidad, pct in zip(

                            tabla["Solicitudes"],

                            tabla["Participacion_Pct"]
                        )
                    ],

                    textposition="outside",

                    cliponaxis=False,

                    customdata=tabla[
                        "pod_name"
                    ],

                    hovertemplate=(

                        "%{customdata}<br>"

                        "Solicitudes: %{x}"

                        "<extra></extra>"
                    )
                )
            )

            style_chart(
                fig,
                height=300,
                showlegend=False
            )

            fig.update_xaxes(

                range=[
                    0,
                    max(maximo * 1.35, 1)
                ],

                title_text="Solicitudes atendidas"
            )

            fig.update_yaxes(

                automargin=True,

                showgrid=False
            )

            st.plotly_chart(

                fig,

                use_container_width=True,

                config={
                    "displayModeBar": False
                }
            )

            exitosas = balanceo[
                "successful_requests"
            ]

            total = balanceo[
                "total_requests"
            ]

            status_box(

                f"{exitosas} de {total} "
                "solicitudes exitosas",

                (
                    "NORMAL"
                    if exitosas == total
                    and total > 0
                    else "ADVERTENCIA"
                )
            )

            st.caption(
                "Pods participantes: "
                + str(balanceo["unique_pods"])
            )

    # ==============================================
    # LATENCIA Y RENDIMIENTO
    # ==============================================

    with c2:

        with st.container(border=True):

            section_header(
                "Rendimiento de inferencia",
                "Latencia HTTP histórica",
                icon="target"
            )

            a, b = st.columns(2)

            a.metric(

                "Latencia promedio",

                format_number(
                    balanceo["mean_latency_ms"],
                    2
                ) + " ms"
            )

            b.metric(

                "Latencia mediana",

                format_number(
                    balanceo["median_latency_ms"],
                    2
                ) + " ms"
            )

            c, d = st.columns(2)

            c.metric(

                "Latencia P95",

                format_number(
                    balanceo["p95_latency_ms"],
                    2
                ) + " ms"
            )

            d.metric(

                "Latencia máxima",

                format_number(
                    balanceo["max_latency_ms"],
                    2
                ) + " ms"
            )

            e, f = st.columns(2)

            e.metric(

                "Solicitudes por segundo",

                format_number(
                    balanceo["requests_per_second"],
                    2
                )
            )

            f.metric(

                "Tiempo total",

                format_number(
                    balanceo["total_time_seconds"],
                    2
                ) + " s"
            )

            st.caption(
                "P95: percentil 95 de las "
                "latencias observadas durante "
                "la prueba de rendimiento."
            )

    # ==============================================
    # DETALLE DE BALANCEO
    # ==============================================

    with st.expander(
        "Consultar rendimiento por pod"
    ):

        st.dataframe(

            pods_balanceo,

            hide_index=True,

            use_container_width=True
        )

        st.download_button(

            "Descargar resultados de balanceo",

            data=dataframe_to_csv(pods_balanceo),

            file_name="balanceo_carga_pods.csv",

            mime="text/csv",

            icon=":material/download:"
        )

    # ==============================================
    # AUTORRECUPERACION
    # ==============================================

    with st.container(border=True):

        section_header(
            "Autorrecuperación de Kubernetes",
            "Prueba histórica de resiliencia",
            icon="check"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(

            "Tiempo de recuperación",

            format_number(
                autorrecuperacion[
                    "recovery_seconds"
                ],
                2
            ) + " s"
        )

        c2.metric(

            "Solicitudes exitosas",

            (
                str(
                    autorrecuperacion[
                        "successful_requests"
                    ]
                )

                + " / "

                + str(
                    autorrecuperacion[
                        "total_requests"
                    ]
                )
            )
        )

        c3.metric(

            "Tasa de éxito",

            format_percentage(
                autorrecuperacion[
                    "success_rate_pct"
                ]
            )
        )

        c4.metric(

            "Réplicas esperadas",

            autorrecuperacion[
                "expected_replicas"
            ]
        )

        recuperado = (
            autorrecuperacion["recovered"]
            is True
        )

        status_box(

            (
                "Autorrecuperación comprobada"
                if recuperado
                else "Recuperación no completada"
            ),

            (
                "NORMAL"
                if recuperado
                else "CRITICO"
            )
        )

        a, b = st.columns(2)

        with a:

            st.markdown(
                "**Pod eliminado durante la prueba**"
            )

            st.code(

                autorrecuperacion["deleted_pod"],

                language=None
            )

        with b:

            st.markdown(
                "**Pod de reemplazo**"
            )

            st.code(

                autorrecuperacion["replacement_pod"],

                language=None
            )

        st.caption(

            "Versión del modelo durante la prueba: "

            + str(
                autorrecuperacion["model_version"]
            )
        )

        with st.expander(
            "Consultar evidencia de autorrecuperación"
        ):

            st.json(autorrecuperacion)

    # ==============================================
    # ESCALAMIENTO HORIZONTAL
    # ==============================================

    with st.container(border=True):

        section_header(
            "Escalamiento horizontal",
            "Prueba histórica de cambio de réplicas",
            icon="layers"
        )

        scale_up = escalamiento[

            escalamiento["stage"]
            .astype(str)
            .str.lower()
            .eq("scale_up")
        ]

        scale_down = escalamiento[

            escalamiento["stage"]
            .astype(str)
            .str.lower()
            .eq("scale_down")
        ]

        if scale_up.empty or scale_down.empty:

            st.warning(
                "No se localizaron ambas etapas "
                "de escalamiento."
            )

        else:

            subida = scale_up.iloc[0]

            bajada = scale_down.iloc[0]

            total_solicitudes = int(

                escalamiento[
                    "total_requests"
                ].sum()
            )

            total_exitosas = int(

                escalamiento[
                    "successful_requests"
                ].sum()
            )

            total_fallidas = int(

                escalamiento[
                    "failed_requests"
                ].sum()
            )

            tasa = (

                total_exitosas

                / total_solicitudes

                * 100

                if total_solicitudes > 0

                else None
            )

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(

                "Scale Up",

                format_number(
                    subida["scaling_seconds"],
                    2
                ) + " s"
            )

            c2.metric(

                "Scale Down",

                format_number(
                    bajada["scaling_seconds"],
                    2
                ) + " s"
            )

            c3.metric(

                "Solicitudes exitosas",

                f"{total_exitosas} / "
                f"{total_solicitudes}"
            )

            c4.metric(

                "Tasa de éxito",

                (
                    format_percentage(tasa)
                    if tasa is not None
                    else "N/D"
                )
            )

            replicas = [

                int(
                    subida["initial_replicas"]
                ),

                int(
                    subida["target_replicas"]
                ),

                int(
                    bajada["target_replicas"]
                )
            ]

            completado = (

                escalamiento["completed"]
                .astype(str)
                .str.lower()
                .eq("true")
                .all()
            )

            fig = go.Figure(

                go.Scatter(

                    x=[

                        "Configuración inicial",

                        "Scale Up",

                        "Scale Down"
                    ],

                    y=replicas,

                    mode="lines+markers+text",

                    text=replicas,

                    textposition="top center",

                    line=dict(

                        color=COLORS["primary"],

                        width=3
                    ),

                    marker=dict(size=12)
                )
            )

            style_chart(

                fig,

                height=280,

                showlegend=False
            )

            fig.update_yaxes(

                range=[0, max(replicas) + 1],

                dtick=1,

                title_text="Réplicas"
            )

            st.plotly_chart(

                fig,

                use_container_width=True,

                config={
                    "displayModeBar": False
                }
            )

            status_box(

                (
                    "Escalamiento completado "
                    "sin solicitudes fallidas"

                    if completado
                    and total_fallidas == 0
                    and total_exitosas == total_solicitudes
                    and total_solicitudes > 0

                    else "Revisar resultados "
                    "de escalamiento"
                ),

                (
                    "NORMAL"

                    if completado
                    and total_fallidas == 0
                    and total_exitosas == total_solicitudes
                    and total_solicitudes > 0

                    else "ADVERTENCIA"
                )
            )

            st.caption(
                "La gráfica representa los objetivos "
                "de réplicas registrados en cada etapa "
                "de la prueba de escalamiento manual."
            )

        st.dataframe(

            escalamiento,

            hide_index=True,

            use_container_width=True
        )

        st.download_button(

            "Descargar resultados de escalamiento",

            data=dataframe_to_csv(escalamiento),

            file_name="resumen_escalamiento.csv",

            mime="text/csv",

            icon=":material/download:"
        )

    # ==============================================
    # TRAZABILIDAD DE LAS FUENTES
    # ==============================================

    with st.expander(
        "Consultar fuentes originales"
    ):

        st.code(

            "docs/evidencias/"
            "kubernetes_load_balancing.json\n"

            "reports/metrics/"
            "36_balanceo_carga_pods.csv\n"

            "docs/evidencias/"
            "kubernetes_self_healing.json\n"

            "reports/metrics/"
            "40_resumen_escalamiento.csv",

            language=None
        )

    st.caption(
        "Los indicadores históricos se obtienen "
        "directamente de los archivos originales "
        "generados durante las pruebas de Kubernetes."
    )

# ==================================================
# 12. EVIDENCIAS TECNICAS
# ==================================================

def render_evidence():

    with st.container(border=True):

        section_header(
            "Evidencias técnicas del proyecto",
            "Archivos generados durante las pruebas",
            icon="database"
        )

        carpetas = [

            ROOT / "docs" / "evidencias",

            ROOT / "reports" / "metrics"
        ]

        terminos = [

            "kubernetes",

            "k8s",

            "docker",

            "deployment",

            "pod",

            "replica",

            "latency",

            "latencia",

            "load_balanc",

            "balanceo",

            "self_heal",

            "recuper",

            "scaling",

            "escalamiento",

            "resilien",

            "infraestructura"
        ]

        archivos = []

        for carpeta in carpetas:

            if not carpeta.exists():

                continue

            for archivo in carpeta.rglob("*"):

                if not archivo.is_file():

                    continue

                if archivo.suffix.lower() not in [

                    ".csv",

                    ".json",

                    ".txt",

                    ".xml",

                    ".parquet",

                    ".log"
                ]:

                    continue

                nombre = str(

                    archivo.relative_to(ROOT)

                ).lower()

                if any(
                    termino in nombre
                    for termino in terminos
                ):

                    archivos.append(archivo)

        archivos = sorted(
            set(archivos)
        )

        if not archivos:

            st.info(
                "No se localizaron evidencias "
                "mediante los nombres configurados. "
                "Se revisarán las rutas exactas."
            )

            return

        inventario = pd.DataFrame([

            {

                "Archivo": str(
                    archivo.relative_to(ROOT)
                ),

                "Tipo": archivo.suffix,

                "Tamano_KB": round(
                    archivo.stat().st_size / 1024,
                    2
                )
            }

            for archivo in archivos
        ])

        st.dataframe(
            inventario,
            hide_index=True,
            use_container_width=True
        )

        seleccionado = st.selectbox(

            "Consultar evidencia",

            options=archivos,

            format_func=lambda p: str(
                p.relative_to(ROOT)
            ),

            key="infra_evidence"
        )

        if seleccionado.stat().st_size > 5_000_000:

            st.info(
                "Archivo superior a 5 MB. "
                "Consultar directamente en VS Code."
            )

            return

        with st.expander(
            "Vista previa de la evidencia"
        ):

            try:

                if seleccionado.suffix == ".csv":

                    st.dataframe(

                        pd.read_csv(seleccionado),

                        hide_index=True,

                        use_container_width=True
                    )

                elif seleccionado.suffix == ".json":

                    contenido = json.loads(

                        seleccionado.read_text(
                            encoding="utf-8-sig"
                        )
                    )

                    st.json(contenido)

                elif seleccionado.suffix == ".parquet":

                    st.dataframe(

                        pd.read_parquet(
                            seleccionado
                        ).head(500),

                        use_container_width=True
                    )

                else:

                    st.code(

                        seleccionado.read_text(

                            encoding="utf-8",

                            errors="replace"

                        )[:20000],

                        language=None
                    )

            except Exception as error:

                st.warning(
                    f"No fue posible visualizar "
                    f"el archivo: {error}"
                )

        st.download_button(

            "Descargar evidencia seleccionada",

            data=seleccionado.read_bytes(),

            file_name=seleccionado.name,

            mime="application/octet-stream",

            icon=":material/download:"
        )


# ==================================================
# 13. DIAGNOSTICO TECNICO
# ==================================================

def render_diagnostics(estado):

    with st.expander(
        "Consultar diagnóstico técnico"
    ):

        componentes = [

            "health",

            "modelo",

            "mlflow",

            "deployment",

            "service",

            "pods"
        ]

        for componente in componentes:

            consulta = estado[componente]

            st.markdown(
                f"**{componente.upper()}**"
            )

            if consulta["available"]:

                st.success(
                    "Consulta exitosa"
                )

            else:

                st.error(
                    consulta.get(
                        "error",
                        "Sin información"
                    )
                )

        st.caption(
            "Las consultas tienen un tiempo límite "
            "para evitar bloquear indefinidamente "
            "la interfaz."
        )


# ==================================================
# 14. PAGINA PRINCIPAL
# ==================================================

def render():

    page_header(
        "Infraestructura MLOps",
        "Observabilidad y disponibilidad de servicios",
        icon="server"
    )

    if st.button(

        "Actualizar estado de infraestructura",

        icon=":material/refresh:",

        key="refresh_infrastructure"
    ):

        obtener_estado_actual.clear()

    with st.spinner(
        "Consultando servicios y Kubernetes..."
    ):

        estado = obtener_estado_actual()

    pods = obtener_tabla_pods(
        estado
    )

    st.caption(
        "Última consulta: "
        + estado["timestamp"]
        + " | Entorno local Docker Desktop"
    )

    render_kpis(
        estado
    )

    render_architecture(
        estado,
        pods
    )

    render_deployment(
        estado
    )

    render_pods(
        pods
    )

    render_model(
        estado
    )

    render_historical_tests()

    render_evidence()

    render_diagnostics(
        estado
    )

    st.caption(
        "Las consultas de infraestructura son "
        "de solo lectura. La aplicación no ejecuta "
        "eliminaciones de pods, escalamiento "
        "ni modificaciones del despliegue."
    )