# estilos.py
import html
import streamlit as st


def cargar_estilos_globales():
    """Aplica el diseño institucional unificado, responsivo y accesible de MATHESIS."""
    st.markdown("""
        <style>
        /* 1. VISIBILIDAD DEL MENÚ Y ESPACIADO PRINCIPAL */
        #MainMenu { visibility: visible !important; }
        footer { visibility: hidden; }
        .block-container { padding-top: 1.5rem; }

        /* 2. VARIABLES GLOBALES DE TEMA EN AZUL */
        :root, html, body, [data-testid="stAppViewContainer"] {
            --primary-color: #0284c7 !important;
            --stConfig-primaryColor: #0284c7 !important;
        }

        /* 3. BANNER HERO DE PORTADA (INICIO.PY) */
        .hero-banner {
            background: linear-gradient(135deg, rgba(2, 132, 199, 0.08) 0%, rgba(99, 102, 241, 0.08) 100%);
            padding: 32px 24px;
            border-radius: 20px;
            border: 1px solid rgba(2, 132, 199, 0.25);
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
            margin-bottom: 25px;
            text-align: center;
        }

        .hero-badge {
            background: rgba(2, 132, 199, 0.12);
            color: #0369a1;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.5px;
            padding: 6px 14px;
            border-radius: 20px;
            text-transform: uppercase;
            display: inline-block;
            margin-bottom: 12px;
            border: 1px solid rgba(2, 132, 199, 0.32);
        }

        .hero-title {
            font-size: clamp(2.1rem, 4.5vw, 3.15rem);
            font-weight: 900;
            margin: 0;
            letter-spacing: 4px;
            background: linear-gradient(90deg, #0369a1, #4f46e5, #7c3aed);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            line-height: 1.1;
        }

        .hero-subtitle {
            font-size: 17px;
            font-weight: 600;
            margin-top: 10px;
            margin-bottom: 0px;
            opacity: 0.88;
        }

        .footer-copy {
            text-align: center;
            font-size: 12px;
            opacity: 0.78;
            padding-top: 20px;
            border-top: 1px solid rgba(2, 132, 199, 0.22);
        }

        /* 4. BANNER PRINCIPAL DE MÓDULOS */
        .title-container {
            padding: 1.15rem 1.45rem;
            border-radius: 16px;
            background: linear-gradient(135deg, rgba(2, 132, 199, 0.15) 0%, rgba(79, 70, 229, 0.15) 100%);
            border: 1px solid rgba(2, 132, 199, 0.35);
            margin-bottom: 1.35rem;
            box-shadow: 0 4px 15px rgba(2, 132, 199, 0.10);
        }

        .title-text {
            font-size: clamp(1.55rem, 2.8vw, 2.15rem);
            font-weight: 800;
            background: linear-gradient(135deg, #0369a1 0%, #4f46e5 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
            letter-spacing: -0.4px;
            line-height: 1.2;
        }

        /* 5. ESTILIZADO GLOBAL PARA SUBTÍTULOS (H2, H3) CON CONTRASTE WCAG AA */
        .stMarkdown h2, [data-testid="stHeader"] h2 {
            color: #0369a1 !important;
            font-size: 1.32rem !important;
            font-weight: 800 !important;
            border-bottom: 2px solid rgba(3, 105, 161, 0.28) !important;
            padding-bottom: 6px !important;
            margin-top: 1.15rem !important;
            margin-bottom: 0.95rem !important;
            letter-spacing: -0.3px !important;
        }

        .stMarkdown h3, [data-testid="stSubheader"] h3 {
            color: #0369a1 !important;
            font-size: 1.12rem !important;
            font-weight: 700 !important;
            border-left: 4px solid #0369a1 !important;
            padding-left: 10px !important;
            margin-top: 0.95rem !important;
            margin-bottom: 0.75rem !important;
        }

        /* 6. CONTENEDORES NATIVOS CON BORDE (TARJETAS) Y COLUMNAS SEGURAS */
        [data-testid="stColumn"], [data-testid="column"] {
            min-width: 0 !important;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: linear-gradient(135deg, rgba(2, 132, 199, 0.04) 0%, rgba(99, 102, 241, 0.04) 100%) !important;
            border: 1px solid rgba(2, 132, 199, 0.28) !important;
            border-radius: 16px !important;
            box-shadow: 0 4px 14px rgba(2, 132, 199, 0.07) !important;
            transition: border-color 0.22s ease, box-shadow 0.22s ease !important;
            margin-bottom: 1rem !important;
            max-width: 100% !important;
        }

        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: #0284c7 !important;
            box-shadow: 0 6px 18px rgba(2, 132, 199, 0.14) !important;
        }

        /* 7. TÍTULOS Y SUBTÍTULOS RESALTADOS DENTRO DE LAS TARJETAS */
        .card-header-title {
            background: linear-gradient(135deg, #0369a1 0%, #4f46e5 100%);
            color: #ffffff !important;
            font-size: 16px;
            font-weight: 800;
            padding: 8px 16px;
            border-radius: 10px;
            display: inline-block;
            max-width: 100%;
            margin-bottom: 14px;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.22);
            line-height: 1.3;
        }

        .card-subheader-title {
            color: #0369a1 !important;
            font-size: 15px;
            font-weight: 700;
            border-bottom: 2px solid rgba(3, 105, 161, 0.28);
            padding-bottom: 6px;
            margin-top: 10px;
            margin-bottom: 12px;
        }

        /* 8. DISEÑO MODERNO Y ACCESIBLE DE PESTAÑAS (ST.TABS) */
        [data-baseweb="tab-list"] {
            gap: 8px !important;
            background-color: rgba(2, 132, 199, 0.06) !important;
            padding: 7px 9px !important;
            border-radius: 14px !important;
            border: 1px solid rgba(2, 132, 199, 0.20) !important;
            margin-bottom: 18px !important;
            flex-wrap: wrap !important;
            row-gap: 6px !important;
        }

        button[data-baseweb="tab"] {
            border-radius: 10px !important;
            padding: 8px 14px !important;
            font-weight: 700 !important;
            font-size: 14px !important;
            color: inherit !important;
            opacity: 0.78 !important;
            background-color: transparent !important;
            border: 1px solid transparent !important;
            transition: all 0.2s ease-in-out !important;
            white-space: nowrap !important;
        }

        button[data-baseweb="tab"]:hover {
            opacity: 1 !important;
            color: #0369a1 !important;
            background: rgba(2, 132, 199, 0.12) !important;
            border: 1px solid rgba(2, 132, 199, 0.28) !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            opacity: 1 !important;
            color: #ffffff !important;
            background: linear-gradient(135deg, #0369a1 0%, #4f46e5 100%) !important;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.30) !important;
            border: 1px solid rgba(255, 255, 255, 0.25) !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] p,
        button[data-baseweb="tab"][aria-selected="true"] span {
            color: #ffffff !important;
            font-weight: 800 !important;
        }

        button[data-baseweb="tab"]:focus-visible,
        button:focus-visible,
        a:focus-visible {
            outline: 2px solid #0284c7 !important;
            outline-offset: 2px !important;
        }

        [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {
            display: none !important;
        }

        /* 9. BARRA LATERAL UNIFICADA Y RESPONSIVA (SIDEBAR) */
        [data-testid="stSidebar"], section[data-testid="stSidebar"] {
            width: 100% !important;
            min-width: 265px !important;
            max-width: 295px !important;
            border-right: 1px solid rgba(2, 132, 199, 0.2) !important;
        }

        @media (max-width: 768px) {
            [data-testid="stSidebar"], section[data-testid="stSidebar"] {
                min-width: 220px !important;
                max-width: 250px !important;
            }
        }

        [data-testid="stSidebarNav"] ul li div a, [data-testid="stSidebarNav"] a {
            border-radius: 11px !important;
            padding: 9px 13px !important;
            margin: 4px 8px !important;
            border: 1px solid rgba(2, 132, 199, 0.18) !important;
            background-color: rgba(2, 132, 199, 0.03) !important;
            transition: all 0.2s ease-in-out !important;
            white-space: nowrap !important;
        }

        [data-testid="stSidebarNav"] ul li div a:hover, [data-testid="stSidebarNav"] a:hover {
            border-color: #0284c7 !important;
            background: rgba(2, 132, 199, 0.12) !important;
            box-shadow: 0 3px 10px rgba(2, 132, 199, 0.16) !important;
            transform: translateX(3px);
        }

        [data-testid="stSidebarNav"] ul li div a[aria-current="page"],
        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: linear-gradient(135deg, #0369a1 0%, #4f46e5 100%) !important;
            border: 1px solid #0284c7 !important;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.28) !important;
        }

        [data-testid="stSidebarNav"] ul li div a[aria-current="page"] span,
        [data-testid="stSidebarNav"] a[aria-current="page"] span {
            color: #ffffff !important;
            font-weight: 800 !important;
            letter-spacing: 0.2px !important;
        }

        [data-testid="stSidebarNav"] ul li div a span, [data-testid="stSidebarNav"] a span {
            font-size: 14px !important;
            font-weight: 600 !important;
        }

        /* 10. ENLACES Y TARJETAS DE PORTADA */
        [data-testid="stPageLink-NavLink"] {
            background-color: transparent !important;
            border: none !important;
            padding: 0 !important;
        }

        [data-testid="stPageLink-NavLink"] p {
            color: #0369a1 !important;
            font-size: 18px !important;
            font-weight: 800 !important;
        }

        [data-testid="stPageLink-NavLink"]:hover p {
            color: #0284c7 !important;
            text-decoration: underline !important;
        }

        .module-badge {
            background: rgba(2, 132, 199, 0.12);
            color: #0369a1;
            font-size: 11px;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 8px;
            border: 1px solid rgba(2, 132, 199, 0.30);
            text-transform: uppercase;
            letter-spacing: 0.8px;
            display: inline-block;
            margin-bottom: 6px;
        }

        .menu-header-container {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-top: 25px;
            margin-bottom: 20px;
        }

        .menu-header-title {
            background: linear-gradient(135deg, #0369a1 0%, #4f46e5 100%);
            color: #ffffff !important;
            font-size: 15px;
            font-weight: 800;
            letter-spacing: 1.4px;
            padding: 8px 18px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(2, 132, 199, 0.28);
            text-transform: uppercase;
        }

        .menu-header-line {
            flex-grow: 1;
            height: 2px;
            background: linear-gradient(90deg, rgba(2, 132, 199, 0.4), transparent);
            border-radius: 2px;
        }

        .formal-card {
            background-color: rgba(2, 132, 199, 0.05);
            border: 1px solid rgba(2, 132, 199, 0.25);
            border-left: 4px solid #0369a1;
            padding: 20px 24px;
            border-radius: 10px;
            margin-bottom: 24px;
        }

        .formal-title {
            font-size: 21px;
            font-weight: 700;
            margin-bottom: 14px;
            letter-spacing: 0.4px;
        }

        .author-card {
            background-color: rgba(2, 132, 199, 0.03);
            border: 1px solid rgba(2, 132, 199, 0.2);
            border-radius: 10px;
            padding: 18px 20px;
            height: 100%;
        }

        .author-name {
            font-size: 17px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .author-affiliation {
            font-size: 13px;
            opacity: 0.85;
            margin-bottom: 10px;
            line-height: 1.4;
        }

        .author-email {
            font-size: 13px;
            font-family: monospace;
        }

        /* 11. RESCATE GLOBAL DE MÉTRICAS (CERO TRUNCAMIENTO "...") */
        [data-testid="stMetric"] {
            background: rgba(2, 132, 199, 0.045) !important;
            border: 1px solid rgba(2, 132, 199, 0.20) !important;
            border-radius: 12px !important;
            padding: 11px 14px !important;
            min-width: 0 !important;
        }

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] > div,
        [data-testid="stMetricLabel"] p {
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
            word-break: break-word !important;
            line-height: 1.3 !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
            opacity: 0.88 !important;
        }

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] > div {
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
            font-size: clamp(1.15rem, 1.55vw, 1.65rem) !important;
            font-weight: 800 !important;
            line-height: 1.25 !important;
        }

        [data-testid="stMetricDelta"],
        [data-testid="stMetricDelta"] > div {
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
            font-size: 0.82rem !important;
        }

        /* 12. TABLAS MARKDOWN RESPONSIVAS (NUNCA SE SALEN DE SU TARJETA) */
        [data-testid="stMarkdownContainer"] {
            max-width: 100% !important;
            overflow-x: auto !important;
        }

        [data-testid="stMarkdownContainer"] table {
            width: 100% !important;
            border-collapse: collapse !important;
            margin: 0.45rem 0 0.9rem 0 !important;
            font-size: 0.92rem !important;
        }

        [data-testid="stMarkdownContainer"] th,
        [data-testid="stMarkdownContainer"] td {
            padding: 8px 10px !important;
            vertical-align: middle !important;
            line-height: 1.4 !important;
        }

        /* 13. FÓRMULAS KATEX SIN SCROLLBARS FANTASMA EN MATRICES PEQUEÑAS */
        [data-testid="stLatex"] {
            max-width: 100% !important;
            overflow-x: auto !important;
            overflow-y: hidden !important;
        }

        [data-testid="stLatex"] > div {
            overflow-x: auto !important;
            overflow-y: hidden !important;
            padding: 2px 4px !important;
        }

        .katex-display {
            overflow-x: auto !important;
            overflow-y: hidden !important;
            padding: 4px 6px !important;
            margin: 0.45rem 0 !important;
            max-width: 100% !important;
        }

        .katex-display::-webkit-scrollbar,
        [data-testid="stMarkdownContainer"]::-webkit-scrollbar,
        [data-testid="stLatex"]::-webkit-scrollbar {
            height: 6px;
        }

        .katex-display::-webkit-scrollbar-thumb,
        [data-testid="stMarkdownContainer"]::-webkit-scrollbar-thumb,
        [data-testid="stLatex"]::-webkit-scrollbar-thumb {
            background: rgba(2, 132, 199, 0.35);
            border-radius: 6px;
        }

        /* 14. TARJETAS KPI RESPONSIVAS Y BADGE DE SOPORTE */
        .mathesis-kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
            gap: 12px;
            margin: 8px 0 14px 0;
            width: 100%;
        }

        .mathesis-kpi-card {
            background: rgba(2, 132, 199, 0.05);
            border: 1px solid rgba(2, 132, 199, 0.22);
            border-left: 4px solid #0369a1;
            border-radius: 12px;
            padding: 12px 14px;
            min-width: 0;
        }

        .mathesis-kpi-label {
            font-size: 0.83rem;
            font-weight: 700;
            opacity: 0.82;
            margin-bottom: 4px;
            line-height: 1.25;
            word-break: break-word;
        }

        .mathesis-kpi-value {
            font-size: clamp(1.1rem, 1.55vw, 1.5rem);
            font-weight: 800;
            line-height: 1.25;
            overflow-wrap: anywhere;
            word-break: break-word;
        }

        .mathesis-kpi-sub {
            font-size: 0.80rem;
            margin-top: 4px;
            opacity: 0.80;
            line-height: 1.3;
        }

        .mathesis-kpi-sub.pos { color: #15803d; opacity: 1; font-weight: 600; }
        .mathesis-kpi-sub.neg { color: #b91c1c; opacity: 1; font-weight: 600; }

        .mathesis-soporte-box {
            background: rgba(3, 105, 161, 0.08);
            border: 1.5px solid rgba(3, 105, 161, 0.35);
            border-left: 5px solid #0369a1;
            border-radius: 12px;
            padding: 10px 16px;
            margin: 8px 0 14px 0;
            font-size: 0.95rem;
            line-height: 1.45;
        }

        .mathesis-soporte-tag {
            display: inline-block;
            background: #0369a1;
            color: #ffffff;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.8px;
            text-transform: uppercase;
            padding: 2px 8px;
            border-radius: 6px;
            margin-right: 8px;
            vertical-align: middle;
        }
        </style>
    """, unsafe_allow_html=True)


def encabezado_pagina(titulo: str, subtitulo: str = ""):
    """Renderiza el banner institucional de la página con texto sanitizado."""
    seguro = html.escape(str(titulo))
    st.markdown(
        '<div class="title-container"><h1 class="title-text">' + seguro + "</h1></div>",
        unsafe_allow_html=True,
    )
    if subtitulo:
        st.markdown(subtitulo)


def header_tarjeta(texto: str):
    """Encabezado principal de tarjeta con texto sanitizado contra XSS."""
    seguro = html.escape(str(texto))
    st.markdown('<div class="card-header-title">' + seguro + "</div>", unsafe_allow_html=True)


def subheader_tarjeta(texto: str):
    """Subtítulo de tarjeta con texto sanitizado contra XSS."""
    seguro = html.escape(str(texto))
    st.markdown('<div class="card-subheader-title">' + seguro + "</div>", unsafe_allow_html=True)


def titulo_tarjeta(texto: str, sub: bool = False):
    """Función compatible con páginas que usan el parámetro opcional sub."""
    if sub:
        subheader_tarjeta(texto)
    else:
        header_tarjeta(texto)


def mostrar_kpis(items, max_por_fila: int = 3):
    """
    Renderiza tarjetas KPI responsivas que nunca truncan valores largos con '...'.
    Acepta una lista de diccionarios {"label", "value", "delta"/"sub"} o tuplas (label, value[, delta]).
    """
    if not items:
        return
    normalizados = []
    for it in items:
        if isinstance(it, dict):
            normalizados.append({
                "label": str(it.get("label", "")),
                "value": str(it.get("value", "")),
                "sub": str(it.get("delta") or it.get("sub") or ""),
            })
        elif isinstance(it, (list, tuple)) and len(it) >= 2:
            normalizados.append({
                "label": str(it[0]),
                "value": str(it[1]),
                "sub": str(it[2]) if len(it) >= 3 and it[2] is not None else "",
            })
    paso = max(1, int(max_por_fila))
    for i in range(0, len(normalizados), paso):
        bloque = normalizados[i : i + paso]
        tarjetas = []
        for kpi in bloque:
            lbl = html.escape(kpi["label"])
            val = html.escape(kpi["value"])
            sub_raw = kpi["sub"].strip()
            sub_html = ""
            if sub_raw:
                cls = "pos" if sub_raw.startswith("+") else ("neg" if sub_raw.startswith(("-", "−")) else "")
                sub_html = '<div class="mathesis-kpi-sub ' + cls + '">' + html.escape(sub_raw) + "</div>"
            tarjetas.append(
                '<div class="mathesis-kpi-card">'
                '<div class="mathesis-kpi-label">' + lbl + "</div>"
                '<div class="mathesis-kpi-value">' + val + "</div>"
                + sub_html
                + "</div>"
            )
        st.markdown('<div class="mathesis-kpi-grid">' + "".join(tarjetas) + "</div>", unsafe_allow_html=True)


def badge_soporte(texto_soporte: str, etiqueta: str = "Soporte"):
    """Destaca explícitamente el soporte o dominio de validez de una distribución o modelo."""
    eti = html.escape(str(etiqueta))
    txt = html.escape(str(texto_soporte))
    st.markdown(
        '<div class="mathesis-soporte-box">'
        '<span class="mathesis-soporte-tag">' + eti + "</span>"
        "<span>" + txt + "</span>"
        "</div>",
        unsafe_allow_html=True,
    )
