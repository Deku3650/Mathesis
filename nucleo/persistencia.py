# nucleo/persistencia.py
"""
Serialización segura del inventario de sesión (.json sin eval/pickle) y generador
de reportes académicos en Markdown / LaTeX listos para Overleaf, Typst o GitHub.
"""
from __future__ import annotations

import json
import math
import re
import sys

import sympy as sp

from nucleo.seguridad import parse_seguro


def _obtener_session_state():
    st_mod = sys.modules.get("streamlit")
    return getattr(st_mod, "session_state", {}) if st_mod is not None else {}


def _serializar_matriz_sp(mat: sp.MatrixBase) -> list[list[str]]:
    return [[str(mat[i, j]) for j in range(mat.cols)] for i in range(mat.rows)]


def _deserializar_matriz_sp(filas: list, max_dim: int = 12) -> sp.Matrix:
    if not isinstance(filas, list) or not filas or len(filas) > max_dim:
        raise ValueError("Dimensiones de matriz fuera de rango.")
    n_cols = len(filas[0]) if isinstance(filas[0], list) else 0
    if n_cols == 0 or n_cols > max_dim or any(not isinstance(f, list) or len(f) != n_cols for f in filas):
        raise ValueError("Estructura rectangular de matriz inválida.")
    loc = {"i": sp.I, "j": sp.I, "I": sp.I}
    parsed = []
    for f in filas:
        fila_sp = []
        for celda in f:
            val = parse_seguro(str(celda), local_dict=loc)
            if val is None or not isinstance(val, sp.Expr):
                raise ValueError(f"Entrada no válida en matriz: {celda!r}")
            fila_sp.append(val)
        parsed.append(fila_sp)
    return sp.Matrix(parsed)


def exportar_inventario_json(estado=None) -> str:
    """Serializa el inventario matemático y financiero de la sesión activa a JSON seguro."""
    est = _obtener_session_state() if estado is None else estado
    payload = {
        "formato": "mathesis_inventario_v1",
        "mis_matrices": {
            str(k): _serializar_matriz_sp(v)
            for k, v in est.get("mis_matrices", {}).items()
            if isinstance(v, sp.MatrixBase)
        },
        "mis_vectores": {
            str(k): [str(x) for x in v]
            for k, v in est.get("mis_vectores", {}).items()
            if isinstance(v, (sp.MatrixBase, list, tuple))
        },
        "mis_transformaciones": {
            str(k): {
                "dim_V": int(v["dim_V"]),
                "dim_W": int(v["dim_W"]),
                "espacio_V": str(v.get("espacio_V", "")),
                "espacio_W": str(v.get("espacio_W", "")),
                "variables": [str(s) for s in v.get("variables", [])],
                "matriz_asociada": _serializar_matriz_sp(v["matriz_asociada"]),
                "regla": _serializar_matriz_sp(v["regla"]),
                "base_dominio": _serializar_matriz_sp(v["base_dominio"]),
                "base_codominio": _serializar_matriz_sp(v["base_codominio"]),
            }
            for k, v in est.get("mis_transformaciones", {}).items()
            if isinstance(v, dict) and "matriz_asociada" in v
        },
        "mis_complejos": {
            str(k): str(v)
            for k, v in est.get("mis_complejos", {}).items()
        },
        "mis_inversiones": {
            str(k): {
                str(ik): (float(iv) if isinstance(iv, (int, float)) and not isinstance(iv, bool) else str(iv))
                for ik, iv in v.items()
            }
            for k, v in est.get("mis_inversiones", {}).items()
            if isinstance(v, dict)
        },
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def importar_inventario_json(contenido_json: str, estado=None) -> dict[str, int]:
    """Reconstruye y fusiona un inventario JSON usando exclusivamente parse_seguro (cero eval/pickle)."""
    if not isinstance(contenido_json, str) or len(contenido_json) > 262_144:
        raise ValueError("El archivo JSON está vacío o supera el límite de seguridad (256 KB).")
    data = json.loads(contenido_json)
    if not isinstance(data, dict) or data.get("formato") != "mathesis_inventario_v1":
        raise ValueError("Formato de respaldo no reconocido (se esperaba 'mathesis_inventario_v1').")

    est = _obtener_session_state() if estado is None else estado
    for k_cat in ("mis_matrices", "mis_vectores", "mis_transformaciones", "mis_complejos", "mis_inversiones"):
        if k_cat not in est or not isinstance(est[k_cat], dict):
            est[k_cat] = {}

    loc = {"i": sp.I, "j": sp.I, "I": sp.I}
    conteo = {"matrices": 0, "vectores": 0, "transformaciones": 0, "complejos": 0, "inversiones": 0}

    for k, filas in list((data.get("mis_matrices") or {}).items())[:100]:
        est["mis_matrices"][str(k)[:40]] = _deserializar_matriz_sp(filas)
        conteo["matrices"] += 1

    for k, comps in list((data.get("mis_vectores") or {}).items())[:100]:
        if not isinstance(comps, list) or not (1 <= len(comps) <= 12):
            raise ValueError(f"Vector inválido: {k}")
        vals = [parse_seguro(str(c), local_dict=loc) for c in comps]
        if any(v is None or not isinstance(v, sp.Expr) for v in vals):
            raise ValueError(f"Componente inválida en vector {k}")
        est["mis_vectores"][str(k)[:40]] = sp.Matrix(vals)
        conteo["vectores"] += 1

    for k, tl in list((data.get("mis_transformaciones") or {}).items())[:50]:
        if not isinstance(tl, dict):
            raise ValueError(f"Transformación inválida: {k}")
        dim_v, dim_w = int(tl["dim_V"]), int(tl["dim_W"])
        if not (1 <= dim_v <= 8 and 1 <= dim_w <= 8):
            raise ValueError("Dimensiones de transformación fuera de rango.")
        vars_sp = [sp.Symbol(re.sub(r"[^a-zA-Z0-9_]", "", str(vn)) or f"x_{idx+1}") for idx, vn in enumerate(tl.get("variables", []))]
        mat_a = _deserializar_matriz_sp(tl["matriz_asociada"])
        regla_m = _deserializar_matriz_sp(tl["regla"])
        b_dom = _deserializar_matriz_sp(tl["base_dominio"])
        b_cod = _deserializar_matriz_sp(tl["base_codominio"])
        est["mis_transformaciones"][str(k)[:40]] = {
            "dim_V": dim_v,
            "dim_W": dim_w,
            "espacio_V": str(tl.get("espacio_V", r"\mathbb{R}^{" + str(dim_v) + "}"))[:80],
            "espacio_W": str(tl.get("espacio_W", r"\mathbb{R}^{" + str(dim_w) + "}"))[:80],
            "variables": vars_sp,
            "matriz_asociada": mat_a,
            "regla": regla_m,
            "base_dominio": b_dom,
            "base_codominio": b_cod,
        }
        conteo["transformaciones"] += 1

    for k, z_str in list((data.get("mis_complejos") or {}).items())[:100]:
        z_val = parse_seguro(str(z_str), local_dict=loc)
        if z_val is None or not isinstance(z_val, sp.Expr) or z_val.free_symbols:
            raise ValueError(f"Número complejo inválido: {k}")
        est["mis_complejos"][str(k)[:40]] = sp.simplify(z_val)
        conteo["complejos"] += 1

    for k, inv in list((data.get("mis_inversiones") or {}).items())[:100]:
        if not isinstance(inv, dict):
            raise ValueError(f"Inversión inválida: {k}")
        limpio = {}
        for ik, iv in inv.items():
            if isinstance(iv, (int, float)) and not isinstance(iv, bool):
                if not math.isfinite(float(iv)):
                    raise ValueError("Valor numérico no finito en inversión.")
                limpio[str(ik)[:40]] = float(iv)
            else:
                limpio[str(ik)[:40]] = str(iv)[:120]
        est["mis_inversiones"][str(k)[:40]] = limpio
        conteo["inversiones"] += 1

    return conteo


def construir_reporte_markdown(titulo: str, secciones: list[tuple[str, list[str]]]) -> str:
    """
    Construye un documento académico en Markdown con fórmulas LaTeX ($$...$$ y $...$)
    a partir de una lista de (subtitulo, lineas_markdown_o_formulas).
    """
    partes = [f"# {titulo}\n\n*Generado con MATHESIS V1.0 — Facultad de Ciencias, UNAM*\n"]
    for sub, lineas in secciones:
        partes.append(f"## {sub}")
        for ln in lineas:
            if ln:
                partes.append(str(ln))
    return "\n\n".join(partes) + "\n"
