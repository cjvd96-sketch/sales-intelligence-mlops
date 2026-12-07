import base64
import resvg_py
import html
import math

import streamlit as st
import plotly.graph_objects as go


# ==================================================
# 1. IDENTIDAD VISUAL
# EXECUTIVE BLUE PREMIUM
# ==================================================

COLORS = {
    "navy": "#0B1F35",
    "navy_light": "#18354F",
    "primary": "#0057D9",
    "primary_light": "#EAF2FF",
    "steel": "#699AC8",
    "steel_light": "#A8C8E5",
    "background": "#F2F4F7",
    "white": "#FFFFFF",
    "text": "#101828",
    "muted": "#667085",
    "border": "#DFE5EC",
    "success": "#16A34A",
    "success_light": "#E6F5EC",
    "warning": "#D97706",
    "warning_light": "#FFF4E5",
    "danger": "#DC2626",
    "danger_light": "#FDECEC",
    "neutral": "#94A3B8"
}


CHART_PALETTE = [
    "#0057D9",
    "#699AC8",
    "#18354F",
    "#A8C8E5",
    "#4876A8",
    "#CBD5E1"
]


STATUS_COLORS = {
    "NORMAL": COLORS["success"],
    "ADVERTENCIA": COLORS["warning"],
    "CRITICO": COLORS["danger"],
    "NO EVALUABLE": COLORS["neutral"]
}


# ==================================================
# 2. ICONOGRAFIA
# ==================================================

ICONS = {

    "home":
        '<path d="m3 10 9-7 9 7v10H3z"/>'
        '<path d="M9 20v-7h6v7"/>',

    "sales":
        '<path d="M4 20V10"/>'
        '<path d="M10 20V4"/>'
        '<path d="M16 20V13"/>'
        '<path d="M22 20V7"/>',

    "forecast":
        '<path d="m3 17 6-6 4 4 8-8"/>'
        '<path d="M15 7h6v6"/>',

    "drift":
        '<path d="M2 12h5l3-8 4 16 3-8h5"/>',

    "bell":
        '<path d="M18 8a6 6 0 0 0-12 0'
        'c0 7-3 7-3 9h18c0-2-3-2-3-9"/>'
        '<path d="M10 21h4"/>',

    "layers":
        '<path d="m12 3 10 6-10 6L2 9z"/>'
        '<path d="m2 13 10 6 10-6"/>'
        '<path d="m2 17 10 5 10-5"/>',

    "target":
        '<circle cx="12" cy="12" r="9"/>'
        '<circle cx="12" cy="12" r="5"/>'
        '<circle cx="12" cy="12" r="1"/>',

    "calendar":
        '<rect x="3" y="5" width="18" height="16" rx="2"/>'
        '<path d="M7 3v4M17 3v4M3 10h18"/>',

    "check":
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="m8 12 3 3 5-6"/>',

    "alert":
        '<path d="m12 3 10 18H2z"/>'
        '<path d="M12 9v5M12 17v1"/>',

    "store":
        '<path d="M3 9h18l-2-6H5z"/>'
        '<path d="M4 9v12h16V9"/>'
        '<path d="M9 21v-7h6v7"/>',

    "database":
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M3 5v14c0 4 18 4 18 0V5"/>'
        '<path d="M3 12c0 4 18 4 18 0"/>',

    "server":
        '<rect x="3" y="3" width="18" height="7" rx="2"/>'
        '<rect x="3" y="14" width="18" height="7" rx="2"/>'
        '<path d="M7 6.5h1M7 17.5h1"/>'
}


def icon_svg(name, color=None, size=24):

    content = ICONS.get(
        name,
        ICONS["layers"]
    )

    color = color or COLORS["primary"]

    svg = f"""
    <svg
        xmlns="http://www.w3.org/2000/svg"
        width="{size * 3}"
        height="{size * 3}"
        viewBox="0 0 24 24"
        fill="none"
        stroke="{color}"
        stroke-width="1.8"
        stroke-linecap="round"
        stroke-linejoin="round"
    >
        {content}
    </svg>
    """

    png = resvg_py.svg_to_bytes(
        svg_string=svg
    )

    encoded = base64.b64encode(
        bytes(png)
    ).decode("ascii")

    return (
        f'<img src="data:image/png;base64,{encoded}" '
        f'width="{size}" height="{size}" '
        f'style="flex-shrink:0;object-fit:contain;" '
        f'alt="" />'
    )


# ==================================================
# 3. ESTILOS GENERALES
# ==================================================

def apply_styles():

    st.html(
        """
        <style>

        /* FONDO PRINCIPAL */

        .stApp {
            background: #F2F4F7;
            color: #101828;
        }

        [data-testid="stHeader"] {
            background: #F2F4F7;
        }

        .block-container {
            max-width: 1800px;
            padding-top: 2rem;
            padding-bottom: 1.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
        }

        h1, h2, h3, h4 {
            color: #101828;
            letter-spacing: -0.025em;
        }


        /* MENU LATERAL */

        [data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                #0B1F35 0%,
                #102B46 100%
            );
            border-right: none;
        }

        [data-testid="stSidebar"] .stMarkdown,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] small {
            color: #FFFFFF;
        }

        [data-testid="stSidebar"] button {
            color: #FFFFFF;
        }

        [data-testid="stSidebar"] button[kind="secondary"] {
            background: transparent;
            border: 1px solid transparent;
            text-align: left;
            border-radius: 8px;
            min-height: 44px;
        }

        [data-testid="stSidebar"] button[kind="secondary"]:hover {
            background: #18354F;
            color: #FFFFFF;
        }

        [data-testid="stSidebar"] button[kind="primary"] {
            background: #0057D9;
            border: 1px solid #0057D9;
            color: #FFFFFF;
            border-radius: 8px;
            min-height: 44px;
        }


        /* IDENTIDAD DE LA PLATAFORMA */

        .brand-container {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-top: 12px;
            margin-bottom: 18px;
        }

        .brand-symbol {
            background: #0057D9;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            width: 47px;
            height: 47px;
            flex-shrink: 0;
        }

        .brand-title {
            color: #FFFFFF;
            font-size: 19px;
            font-weight: 750;
            letter-spacing: 0.3px;
            line-height: 1.15;
        }

        .brand-subtitle {
            color: #B8CBDD;
            font-size: 12px;
            line-height: 1.5;
            margin-bottom: 18px;
        }

        .sidebar-divider {
            height: 1px;
            background: #40566B;
            margin: 18px 0;
        }

        .sidebar-label {
            color: #94AEC7;
            font-size: 10px;
            font-weight: 600;
            letter-spacing: 1.5px;
            margin-bottom: 10px;
        }


        /* TITULOS DE PAGINA */

        .page-header {
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 22px;
        }

        .page-icon {
            width: 49px;
            height: 49px;
            border-radius: 10px;
            background: #0057D9;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }

        .page-title {
            font-size: 32px;
            font-weight: 750;
            color: #101828;
            letter-spacing: -1px;
            line-height: 1.15;
        }

        .page-subtitle {
            font-size: 14px;
            color: #667085;
            margin-top: 5px;
        }


        /* TARJETAS KPI */

        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #DFE5EC;
            border-radius: 12px;
            padding: 19px 20px;
            min-height: 145px;
            box-shadow: 0 3px 9px rgba(16,24,40,0.04);
            box-sizing: border-box;
        }

        .kpi-heading {
            display: flex;
            align-items: center;
            gap: 11px;
            margin-bottom: 8px;
        }

        .kpi-label {
            font-size: 12px;
            color: #475467;
            font-weight: 700;
            letter-spacing: 0.4px;
            text-transform: uppercase;
        }

        .kpi-value {
            font-size: 32px;
            font-weight: 750;
            letter-spacing: -1px;
            color: #101828;
            margin-left: 35px;
            line-height: 1.15;
        }

        .kpi-detail {
            color: #667085;
            font-size: 12px;
            margin-left: 35px;
            margin-top: 8px;
        }

        .kpi-delta {
            display: inline-block;
            border-radius: 5px;
            padding: 4px 8px;
            font-size: 11px;
            font-weight: 600;
            margin-left: 35px;
            margin-top: 8px;
        }


        /* CONTENEDORES Y GRAFICOS */

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF;
            border-radius: 12px;
            box-shadow: 0 2px 7px rgba(16,24,40,0.03);
        }

        .section-header {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 2px;
        }

        .section-title {
            font-size: 17px;
            font-weight: 700;
            color: #101828;
        }

        .section-subtitle {
            font-size: 12px;
            color: #667085;
            margin-left: 32px;
            margin-bottom: 14px;
        }


        /* ESTADOS OPERATIVOS */

        .status-box {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 13px 16px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 650;
            margin-top: 10px;
            margin-bottom: 10px;
        }


        /* FILTROS Y TABLAS */

        [data-baseweb="select"] > div {
            background: #FFFFFF;
            border-radius: 7px;
        }

        [data-testid="stDataFrame"] {
            border-radius: 8px;
            overflow: hidden;
        }

        .stDownloadButton button {
            border-radius: 7px;
            font-weight: 600;
        }

        div.stButton > button {
            border-radius: 7px;
            font-weight: 600;
        }


        /* PIE DE PAGINA */

        .dashboard-footer {
            border-top: 1px solid #DFE5EC;
            margin-top: 25px;
            padding: 15px 0;
            font-size: 11px;
            color: #667085;
            display: flex;
            justify-content: space-between;
            gap: 15px;
            flex-wrap: wrap;
        }

        @media (max-width: 800px) {

            .page-title {
                font-size: 25px;
            }

            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }

            .kpi-value {
                font-size: 26px;
            }
        }

        </style>
        """,
    )


# ==================================================
# 4. MARCA Y ENCABEZADOS
# ==================================================

def sidebar_brand():

    st.html(
        f"""
        <div class="brand-container">
            <div class="brand-symbol">
                {icon_svg("sales", "#FFFFFF", 29)}
            </div>
            <div class="brand-title">
                SALES<br>
                INTELLIGENCE<br>
                MLOps
            </div>
        </div>

        <div class="brand-subtitle">
            Inteligencia comercial predictiva
        </div>

        <div class="sidebar-divider"></div>

        <div class="sidebar-label">
            NAVEGACION PRINCIPAL
        </div>
        """,
    )


def page_header(title, subtitle="", icon="home"):

    st.html(
        f"""
        <div class="page-header">

            <div class="page-icon">
                {icon_svg(icon, "#FFFFFF", 27)}
            </div>

            <div>
                <div class="page-title">
                    {html.escape(str(title))}
                </div>

                <div class="page-subtitle">
                    {html.escape(str(subtitle))}
                </div>
            </div>

        </div>
        """,
    )


def section_header(
    title,
    subtitle="",
    icon="sales"
):

    st.html(
        f"""
        <div class="section-header">
            {icon_svg(icon, COLORS["primary"], 22)}
            <div class="section-title">
                {html.escape(str(title))}
            </div>
        </div>

        <div class="section-subtitle">
            {html.escape(str(subtitle))}
        </div>
        """,
    )


# ==================================================
# 5. TARJETAS PERSONALIZADAS
# ==================================================

def kpi_card(
    label,
    value,
    detail="",
    icon="target",
    accent=False,
    delta=None,
    delta_type="success"
):

    value_color = (
        COLORS["primary"]
        if accent
        else COLORS["text"]
    )

    border_style = (
        f"border-left: 4px solid {COLORS['primary']};"
        if accent
        else ""
    )

    detail_html = (
        f'<div class="kpi-detail">'
        f'{html.escape(str(detail))}</div>'
        if detail
        else ""
    )

    delta_html = ""

    if delta is not None:

        delta_colors = {
            "success": ("#166534", "#E6F5EC"),
            "warning": ("#92400E", "#FFF4E5"),
            "danger": ("#991B1B", "#FDECEC"),
            "neutral": ("#475467", "#F2F4F7")
        }

        foreground, background = delta_colors.get(
            delta_type,
            delta_colors["neutral"]
        )

        delta_html = f"""
        <div class="kpi-delta"
            style="
                color:{foreground};
                background:{background};
            ">
            {html.escape(str(delta))}
        </div>
        """

    st.html(
        f"""
        <div class="kpi-card"
            style="{border_style}">

            <div class="kpi-heading">
                {icon_svg(icon, COLORS["primary"], 25)}

                <div class="kpi-label">
                    {html.escape(str(label))}
                </div>
            </div>

            <div class="kpi-value"
                style="color:{value_color}">
                {html.escape(str(value))}
            </div>

            {detail_html}
            {delta_html}

        </div>
        """,
    )


# ==================================================
# 6. ESTADOS Y ALERTAS
# ==================================================

def status_box(message, status="NORMAL"):

    styles = {
        "NORMAL": ("#166534", "#E6F5EC", "check"),
        "ADVERTENCIA": ("#92400E", "#FFF4E5", "alert"),
        "CRITICO": ("#991B1B", "#FDECEC", "alert"),
        "NO EVALUABLE": ("#475467", "#F2F4F7", "alert")
    }

    foreground, background, icon = styles.get(
        status,
        styles["NO EVALUABLE"]
    )

    st.html(
        f"""
        <div class="status-box"
            style="
                background:{background};
                color:{foreground};
            ">

            {icon_svg(icon, foreground, 22)}

            {html.escape(str(message))}

        </div>
        """,
    )


# ==================================================
# 7. TEMA GENERAL PARA PLOTLY
# ==================================================

def style_chart(
    fig,
    height=340,
    showlegend=True
):

    fig.update_layout(

        template="plotly_white",

        height=height,

        paper_bgcolor="#FFFFFF",

        plot_bgcolor="#FFFFFF",

        colorway=CHART_PALETTE,

        font=dict(
            family="Arial, sans-serif",
            size=12,
            color=COLORS["text"]
        ),

        margin=dict(
            l=15,
            r=15,
            t=20,
            b=20
        ),

        showlegend=showlegend,

        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(size=11)
        ),

        hoverlabel=dict(
            bgcolor="#0B1F35",
            font_color="#FFFFFF",
            font_size=12,
            bordercolor="#0B1F35"
        ),

        separators=",.",

        hovermode="closest"
    )

    fig.update_xaxes(
        showgrid=False,
        showline=False,
        zeroline=False,
        tickfont=dict(
            size=11,
            color=COLORS["muted"]
        )
    )

    fig.update_yaxes(
        gridcolor="#E8EDF3",
        showline=False,
        zeroline=False,
        tickfont=dict(
            size=11,
            color=COLORS["muted"]
        )
    )

    return fig


# ==================================================
# 8. FORMATO NUMERICO EN ESPAÃ‘OL
# ==================================================

def format_number(value, decimals=0):

    try:
        value = float(value)

        if not math.isfinite(value):
            return "â€”"

        resultado = f"{value:,.{decimals}f}"

        return resultado.translate(
            str.maketrans({
                ",": ".",
                ".": ","
            })
        )

    except (ValueError, TypeError):
        return "â€”"


def format_percentage(value, decimals=2):

    resultado = format_number(
        value,
        decimals
    )

    if resultado == "â€”":
        return resultado

    return f"{resultado}%"


def format_millions(value, decimals=2):

    try:

        resultado = format_number(
            float(value) / 1_000_000,
            decimals
        )

        if resultado == "â€”":
            return resultado

        return f"{resultado} M"

    except (ValueError, TypeError):

        return "â€”"


# ==================================================
# 9. PIE DE PAGINA
# ==================================================

def dashboard_footer():

    st.html(
        """
        <div class="dashboard-footer">

            <div>
                <strong>Sales Intelligence MLOps</strong>
                |
                Inteligencia comercial, pronosticos
                y monitoreo de modelos
            </div>

            <div>
                Executive Blue Premium
            </div>

        </div>
        """,
    )
# ==================================================
# 10. AJUSTES VISUALES PREMIUM
# ==================================================

def apply_premium_adjustments():

    st.html(
        """
        <style>

        /* CORREGIR TITULO CORTADO */

 [data-testid="stMainBlockContainer"] {
    padding-top: 0.9rem !important;
    padding-bottom: 1.5rem !important;
}

        .page-header {
            margin-top: 0 !important;
            margin-bottom: 12px !important;
        }

        .page-title {
            font-size: 34px !important;
            line-height: 1.25 !important;
            font-weight: 750 !important;
            color: #101828 !important;
        }

        .page-subtitle {
            font-size: 14px !important;
            color: #667085 !important;
        }


        /* REDUCIR ESPACIOS VERTICALES */

        [data-testid="stVerticalBlock"] {
            gap: 0.8rem !important;
        }

        .kpi-card {
            min-height: 130px !important;
            padding: 16px 18px !important;
        }

        .kpi-value {
            font-size: 32px !important;
            margin-left: 0 !important;
        }

        .kpi-detail,
        .kpi-delta {
            margin-left: 0 !important;
        }


        /* CONTENEDORES BLANCOS */

        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stVerticalBlock"][class*="border"] {
            background-color: #FFFFFF !important;
            border: 1px solid #DFE5EC !important;
            border-radius: 12px !important;
            box-shadow: 0 3px 8px rgba(16,24,40,0.04);
        }


        /* ALINEACION DEL MENU LATERAL */

        [data-testid="stSidebar"] .stButton button {
            justify-content: flex-start !important;
            text-align: left !important;
            padding-left: 15px !important;
            min-height: 43px !important;
        }

        [data-testid="stSidebar"]
        [data-testid="stVerticalBlock"] {
            gap: 0.4rem !important;
        }


        /* AJUSTAR MARCA */

        .brand-container {
            margin-top: 0 !important;
            margin-bottom: 12px !important;
        }

        .brand-title {
            font-size: 19px !important;
        }

        .sidebar-divider {
            margin: 12px 0 !important;
        }
/* OPTIMIZACION DE ESPACIOS */

[data-testid="stMainBlockContainer"] {
    padding-top: 4.5rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
}

.page-header {
    margin-bottom: 0 !important;
}

.page-title {
    font-size: 32px !important;
}

.page-subtitle {
    margin-top: 3px !important;
}

.section-subtitle {
    margin-bottom: 4px !important;
}

.kpi-card {
    min-height: 115px !important;
    padding: 14px 16px !important;
}

.kpi-value {
    margin-left: 35px !important;
}

.kpi-detail,
.kpi-delta {
    margin-left: 35px !important;
}


/* FONDOS BLANCOS DE CONTENEDORES */

[data-testid="stLayoutWrapper"]:has(
    > [data-testid="stVerticalBlock"]
) {
    border-radius: 12px;
}

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stVerticalBlockBorderWrapper"] > div,
[data-testid="stVerticalBlockBorderWrapper"]
[data-testid="stVerticalBlock"] {
    background-color: #FFFFFF !important;
}


/* ICONOS Y LOGOTIPO */

.brand-symbol img,
.page-icon img {
    display: block;
    object-fit: contain;
}

.kpi-heading img,
.section-header img,
.status-box img {
    display: inline-block;
    flex-shrink: 0;
}


/* MENU MAS COMPACTO */

[data-testid="stSidebar"] .stButton button {
    min-height: 39px !important;
}

[data-testid="stSidebar"]
[data-testid="stVerticalBlock"] {
    gap: 0.25rem !important;
}

/* AJUSTES FINALES EXECUTIVE BLUE PREMIUM */

[data-testid="stMainBlockContainer"] {
    padding-top: 3.8rem !important;
    padding-bottom: 1rem !important;
}


/* CONTENEDORES BLANCOS */

[data-testid="stMain"]
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stMain"]
[data-testid="stVerticalBlock"][style*="border"],
[data-testid="stMain"]
[data-testid="stLayoutWrapper"][style*="border"] {
    background: #FFFFFF !important;
    border-radius: 12px !important;
    border-color: #DFE5EC !important;
    box-shadow: 0 3px 8px rgba(16,24,40,0.04);
}


/* REDUCIR ESPACIOS */

[data-testid="stMain"]
[data-testid="stVerticalBlock"] {
    gap: 0.6rem !important;
}

.page-header {
    margin-bottom: 0 !important;
}

.section-header {
    margin-bottom: 0 !important;
}

.section-subtitle {
    margin-bottom: 0 !important;
}


/* TARJETAS KPI */

.kpi-card {
    min-height: 105px !important;
    padding: 12px 16px !important;
}

.kpi-heading {
    margin-bottom: 4px !important;
}

.kpi-value {
    font-size: 30px !important;
}

.kpi-detail,
.kpi-delta {
    margin-top: 5px !important;
}


/* MENU LATERAL */

[data-testid="stSidebar"]
[data-testid="stSidebarContent"] {
    padding-top: 1.5rem !important;
}

.brand-container {
    margin-bottom: 8px !important;
}

.brand-subtitle {
    margin-bottom: 10px !important;
}

/* UNIFICACION DE TARJETAS PREMIUM */

.kpi-card {
    height: 125px !important;
    min-height: 125px !important;
    box-sizing: border-box !important;
    padding: 14px 16px !important;
}


/* CONTENEDORES BLANCOS */

[data-testid="stMain"]
[data-testid="stVerticalBlockBorderWrapper"],

[data-testid="stMain"]
[data-testid="stVerticalBlockBorderWrapper"] > div,

[data-testid="stMain"]
[data-testid="stVerticalBlock"][data-test-scroll-behavior] {
    border-radius: 12px;
}

[data-testid="stMain"]
[data-testid="stVerticalBlockBorderWrapper"],

[data-testid="stMain"]
[data-testid="stVerticalBlock"]:has(> div > [data-testid="stPlotlyChart"]),

[data-testid="stMain"]
[data-testid="stVerticalBlock"]:has(> div > [data-testid="stProgress"]) {
    background-color: #FFFFFF !important;
}


/* SOMBRAS SUAVES */

.kpi-card {
    box-shadow: 0 3px 10px rgba(16,24,40,0.06);
}


/* ENCABEZADO COMPACTO */

.page-title {
    font-size: 30px !important;
}

.page-icon {
    width: 45px !important;
    height: 45px !important;
}

.page-header {
    margin-bottom: 0 !important;
}

/* AJUSTE DEFINITIVO DEL ESPACIO SUPERIOR */

[data-testid="stHeader"] {
    background: transparent !important;
    height: 2rem !important;
}

[data-testid="stMainBlockContainer"] {
    padding-top: 1.5rem !important;
    margin-top: 0 !important;
}

[data-testid="stSidebarContent"] {
    padding-top: 0 !important;
}

[data-testid="stSidebarUserContent"] {
    padding-top: 1.5rem !important;
}

.brand-container {
    margin-top: 0 !important;
}

.page-header {
    margin-top: 0 !important;
    margin-bottom: 0 !important;
}

/* COMPACTAR ZONA DE FILTROS */

[data-testid="stMain"]
[data-testid="stVerticalBlock"] {
    gap: 0.35rem !important;
}

.page-header {
    margin-bottom: 0 !important;
    padding-bottom: 0 !important;
}

.page-subtitle {
    margin-top: 2px !important;
    margin-bottom: 0 !important;
}

[data-testid="stCaptionContainer"] {
    margin-top: 0 !important;
    margin-bottom: 0 !important;
}


/* CONTENEDOR DE FILTROS */

[data-testid="stMain"]
[data-testid="stVerticalBlock"]:has(
    > div [data-testid="stDateInput"]
):has(
    > div [data-testid="stMultiSelect"]
) {
    row-gap: 0.25rem !important;
}

[data-testid="stDateInput"] label,
[data-testid="stMultiSelect"] label {
    margin-bottom: 2px !important;
}
/* AJUSTAR ALTURA DEL MENU LATERAL */

/* AJUSTAR ALTURA DEL MENU LATERAL */

[data-testid="stSidebar"]
[data-testid="stSidebarHeader"] {
    height: 24px !important;
    min-height: 24px !important;
    max-height: 24px !important;
    margin: 0 !important;
    padding: 0 !important;
}

[data-testid="stSidebar"]
[data-testid="stLogoSpacer"] {
    height: 0 !important;
    min-height: 0 !important;
}

[data-testid="stSidebar"]
[data-testid="stSidebarContent"] {
    padding-top: 0 !important;
}

[data-testid="stSidebar"]
[data-testid="stSidebarUserContent"] {
    padding-top: 0 !important;
    margin-top: 0 !important;
}

.brand-container {
    margin-top: 0 !important;
    padding-top: 0 !important;
    margin-bottom: 8px !important;
}
        </style>
        """
    )