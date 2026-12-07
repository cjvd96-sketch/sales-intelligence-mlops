import json
import subprocess

import streamlit as st


# ==================================================
# 1. CONFIGURACION DE STREAMLIT
# ==================================================

st.set_page_config(
    page_title="Sales Intelligence MLOps",
    page_icon=":material/monitoring:",
    layout="wide",
    initial_sidebar_state="expanded"
)


from components.styles import (
    apply_styles,
    apply_premium_adjustments,
    sidebar_brand,
    page_header,
    dashboard_footer,
    status_box
)

from components.data_loader import (
    refresh_data
)

from components.api_client import (
    get_api_status,
    get_mlflow_status
)

from views import (
    executive,
    sales,
    forecast,
    data_drift,
    concept_drift,
    alerts,
    infrastructure
)


# ==================================================
# 2. NAVEGACION
# ==================================================

PAGES = {

    "Resumen ejecutivo": {
        "icon": ":material/home:",
        "description":
            "Monitoreo del modelo y desempeño comercial"
    },

    "Análisis de ventas": {
        "icon": ":material/bar_chart:",
        "description":
            "Inteligencia comercial histórica"
    },

    "Predicción de ventas": {
        "icon": ":material/trending_up:",
        "description":
            "Servicio de inferencia predictiva"
    },

    "Data Drift": {
        "icon": ":material/monitoring:",
        "description":
            "Estabilidad estadística de los datos"
    },

    "Concept Drift": {
        "icon": ":material/show_chart:",
        "description":
            "Monitoreo del desempeño predictivo"
    },

    "Alertas comerciales": {
        "icon": ":material/notifications:",
        "description":
            "Gestión de alertas y riesgos"
    },

    "Infraestructura": {
        "icon": ":material/dns:",
        "description":
            "Estado de la arquitectura MLOps"
    }
}


# ==================================================
# 3. CONSULTA DE KUBERNETES
# ==================================================

@st.cache_data(
    ttl=30,
    show_spinner=False
)
def get_kubernetes_replicas():

    try:

        resultado = subprocess.run(
            [
                "kubectl",
                "get",
                "deployment",
                "sales-intelligence-api",
                "-n",
                "sales-intelligence",
                "-o",
                "json"
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=True
        )

        deployment = json.loads(
            resultado.stdout
        )

        return int(
            deployment["status"].get(
                "readyReplicas", 0
            )
        )

    except (
        OSError,
        ValueError,
        KeyError,
        subprocess.SubprocessError
    ):

        return None


# ==================================================
# 4. ESTADO DE SERVICIOS
# ==================================================

@st.cache_data(
    ttl=30,
    show_spinner=False
)
def get_services():

    return {
        "api": get_api_status(),
        "mlflow": get_mlflow_status(),
        "replicas_ready":
            get_kubernetes_replicas()
    }


# ==================================================
# 5. MENU LATERAL
# ==================================================

def render_sidebar(services):

    if "current_page" not in st.session_state:

        st.session_state.current_page = (
            "Resumen ejecutivo"
        )

    with st.sidebar:

        sidebar_brand()

        for page, config in PAGES.items():

            selected = (
                st.session_state.current_page
                == page
            )

            if st.button(
                label=page,
                icon=config["icon"],
                key=f"nav_{page}",
                type=(
                    "primary"
                    if selected
                    else "secondary"
                ),
                use_container_width=True
            ):

                st.session_state.current_page = page

                st.rerun()

        st.markdown(
            '<div class="sidebar-divider"></div>',
            unsafe_allow_html=True
        )

        api = services["api"]

        modelo = api["model"]

        operativo = (
            api["available"]
            and services["mlflow"]["available"]
            and services["replicas_ready"] is not None
            and services["replicas_ready"] > 0
        )

        if operativo:

            status_box(
                "Sistema MLOps operativo",
                "NORMAL"
            )

        else:

            status_box(
                "Revisar servicios MLOps",
                "ADVERTENCIA"
            )

        st.markdown(
            "**Modelo:** Champion V"
            + str(modelo.get("version", "N/D"))
        )

        st.markdown(
            "**API:** "
            + (
                "Operativa"
                if api["available"]
                else "No disponible"
            )
        )

        st.markdown(
            "**MLflow:** "
            + (
                "Operativo"
                if services["mlflow"]["available"]
                else "No disponible"
            )
        )

        replicas = services["replicas_ready"]

        st.markdown(
            "**Réplicas disponibles:** "
            + (
                str(replicas)
                if replicas is not None
                else "N/D"
            )
        )

        st.markdown(
            '<div class="sidebar-divider"></div>',
            unsafe_allow_html=True
        )

        if st.button(
            "Actualizar información",
            icon=":material/refresh:",
            use_container_width=True
        ):

            refresh_data()

            st.rerun()

        st.caption(
            "Sales Intelligence MLOps"
        )


# ==================================================
# 6. PAGINAS PENDIENTES
# ==================================================

def render_pending_page(page):

    page_header(
        page,
        PAGES[page]["description"],
        icon="layers"
    )

    st.info(
        "Módulo en desarrollo. "
        "Se incorporará en la siguiente etapa."
    )


# ==================================================
# 7. EJECUCION DE LA APLICACION
# ==================================================

def main():

    apply_styles()

    apply_premium_adjustments()

    services = get_services()

    render_sidebar(services)

    page = st.session_state.current_page

    try:

        if page == "Resumen ejecutivo":

            executive.render(
                api_status=services["api"],
                replicas_ready=services[
                    "replicas_ready"
                ]
            )

        elif page == "Análisis de ventas":

            sales.render()

        elif page == "Predicción de ventas":

            forecast.render(
                api_status=services["api"]
            )

        elif page == "Data Drift":

            data_drift.render()

        elif page == "Concept Drift":

            concept_drift.render()

        elif page == "Alertas comerciales":

            alerts.render()

        elif page == "Infraestructura":

            infrastructure.render()

        else:

            render_pending_page(page)

    except (
        FileNotFoundError,
        KeyError,
        ValueError
    ) as error:

        st.error(
            "No fue posible cargar la información "
            "del módulo seleccionado."
        )

        with st.expander(
            "Consultar detalle técnico"
        ):

            st.code(str(error))

    dashboard_footer()


if __name__ == "__main__":

    main()