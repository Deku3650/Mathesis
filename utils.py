# utils.py
# Programa: Mathesis V1.0 — Fachada Retrocompatible de Inicialización, Seguridad, Persistencia y UI
# Autores: José Alberto Fernández Cendejas e Ingrid Rebeca Ortega Flores
# -------------------------------------------------------------------------------- #
"""
Fachada central retrocompatible de Mathesis:
- `nucleo/seguridad.py`: parser seguro sin eval, límites de tiempo, evaluación numérica y sanitizador KaTeX.
- `nucleo/persistencia.py`: serialización JSON segura de sesión y generador de reportes Markdown/LaTeX.
- `ui/constructores_lineal.py`: constructores interactivos de matrices, T.L., barra lateral y exportación.
"""
from __future__ import annotations

import sys

import streamlit as st

from nucleo.persistencia import (
    construir_reporte_markdown,
    exportar_inventario_json,
    importar_inventario_json,
)
from nucleo.seguridad import (
    _SAFE_GLOBALS,
    _TRANSFORMACIONES_ESTANDAR,
    calcular_con_limite,
    evaluar_numerico,
    latex_identificador,
    parse_seguro,
    parsear_base_matricial,
)
from ui.constructores_lineal import (
    Crear_Matriz_Simbolica_UI,
    Crear_Transformacion_UI,
    crear_matriz_simbolica_ui,
    crear_transformacion_ui,
    gestionar_inventario_sidebar,
    imprimir_matriz_simbolica,
    leer_expresion_st,
    mostrar_detalle_tl,
    mostrar_figura_segura,
    widget_exportar_reporte,
)


def _st_actual():
    return sys.modules.get("streamlit", st)


def _en_ejecucion_streamlit() -> bool:
    """Devuelve True solo si hay una sesión activa de Streamlit (real o FakeSt)."""
    try:
        return bool(_st_actual().runtime.exists())
    except Exception:
        return False


def inicializar_estado():
    """Inicializa de forma segura todas las estructuras persistentes en st.session_state."""
    if not _en_ejecucion_streamlit():
        return
    st_mod = _st_actual()
    defaults = {
        "mis_matrices": {},
        "mis_vectores": {},
        "mis_transformaciones": {},
        "mis_complejos": {},
        "mis_inversiones": {},
    }
    for clave, valor_inicial in defaults.items():
        if clave not in st_mod.session_state:
            st_mod.session_state[clave] = valor_inicial.copy() if isinstance(valor_inicial, dict) else valor_inicial


if _en_ejecucion_streamlit():
    inicializar_estado()

__all__ = [
    "inicializar_estado",
    "_SAFE_GLOBALS",
    "_TRANSFORMACIONES_ESTANDAR",
    "parse_seguro",
    "evaluar_numerico",
    "calcular_con_limite",
    "parsear_base_matricial",
    "latex_identificador",
    "exportar_inventario_json",
    "importar_inventario_json",
    "construir_reporte_markdown",
    "imprimir_matriz_simbolica",
    "mostrar_figura_segura",
    "leer_expresion_st",
    "gestionar_inventario_sidebar",
    "crear_matriz_simbolica_ui",
    "crear_transformacion_ui",
    "mostrar_detalle_tl",
    "Crear_Matriz_Simbolica_UI",
    "Crear_Transformacion_UI",
    "widget_exportar_reporte",
]
