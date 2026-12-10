# nucleo/seguridad.py
"""
Núcleo matemático puro (sin dependencia de Streamlit):
- Parser simbólico seguro con auditoría previa del árbol AST (evaluate=False, cero eval libre).
- Ejecutor con límite de tiempo (calcular_con_limite).
- Conversión numérica rápida a NumPy y validación de bases matriciales.
- Sanitizador de identificadores de usuario para KaTeX (latex_identificador).
"""
from __future__ import annotations

import concurrent.futures
import math
import re
from types import MappingProxyType

import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

_SAFE_GLOBALS = MappingProxyType({
    "__builtins__": {},
    "Integer": sp.Integer,
    "Float": sp.Float,
    "Rational": sp.Rational,
    "Symbol": sp.Symbol,
    "Add": sp.Add,
    "Mul": sp.Mul,
    "Pow": sp.Pow,
    "pi": sp.pi,
    "E": sp.E,
    "e": sp.E,
    "I": sp.I,
    "oo": sp.oo,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "cot": sp.cot,
    "sec": sp.sec,
    "csc": sp.csc,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sqrt": sp.sqrt,
    "Abs": sp.Abs,
    "abs": sp.Abs,
    "factorial": sp.factorial,
})

_TRANSFORMACIONES_ESTANDAR = standard_transformations + (implicit_multiplication_application, convert_xor)


def parse_seguro(entrada_str, transformaciones=None, local_dict=None):
    """
    Analizador matemático seguro.
    Bloquea inyección de código y ataques de denegación de servicio algebraico.
    """
    if entrada_str is None or not str(entrada_str).strip():
        return None

    entrada_str = str(entrada_str).strip()
    if len(entrada_str) > 1000:
        raise ValueError("La expresión es demasiado larga (máximo 1000 caracteres).")

    if re.search(r"\.[a-zA-Z_]", entrada_str):
        raise ValueError("El acceso a atributos (.) no está permitido por seguridad.")

    if "__" in entrada_str:
        raise ValueError("El uso de dunders (__) no está permitido.")

    palabras_prohibidas = r"\b(import|eval|exec|compile|open|globals|locals|getattr|setattr|delattr|os|sys|subprocess)\b"
    if re.search(palabras_prohibidas, entrada_str):
        raise ValueError("Uso de comandos de sistema no permitidos.")

    for m_exp in re.finditer(r"(\*\*|\^)\s*[+-]?(\d+)", entrada_str):
        if int(m_exp.group(2)) > 5000:
            raise ValueError("Exponente numérico demasiado grande (máximo 5000).")
    if re.search(r"(\*\*|\^)\s*[^+\-*/(),\s]+\s*(\*\*|\^)", entrada_str):
        raise ValueError("Use paréntesis explícitos en potencias anidadas y evite torres exponenciales.")
    for m_fac in re.finditer(r"(?:factorial\s*\(\s*(\d+)|(\d+)\s*!)", entrada_str):
        n_f = int(m_fac.group(1) or m_fac.group(2))
        if n_f > 5000:
            raise ValueError("Factorial demasiado grande (máximo 5000).")

    if transformaciones is None:
        transformaciones = _TRANSFORMACIONES_ESTANDAR
    if local_dict is None:
        local_dict = {}

    arbol = parse_expr(
        entrada_str,
        transformations=transformaciones,
        global_dict=dict(_SAFE_GLOBALS),
        local_dict=local_dict,
        evaluate=False,
    )

    def _validar_nodo_seguro(nodo):
        for hijo in getattr(nodo, "args", ()):
            _validar_nodo_seguro(hijo)
        if isinstance(nodo, sp.Integer) and abs(int(nodo)).bit_length() > 14_000:
            raise ValueError("Entero demasiado grande.")
        if isinstance(nodo, sp.factorial):
            arg = nodo.args[0]
            if not getattr(arg, "free_symbols", None):
                val_a = abs(complex(sp.N(arg, 15)))
                if not math.isfinite(val_a) or val_a > 5000:
                    raise ValueError("Factorial demasiado grande (máximo 5000).")
        elif isinstance(nodo, sp.Pow):
            base_n, exp_n = nodo.args
            if not getattr(exp_n, "free_symbols", None):
                val_e = abs(complex(sp.N(exp_n, 15)))
                if not math.isfinite(val_e) or val_e > 5000:
                    raise ValueError("Exponente numérico demasiado grande (máximo 5000).")
                if not getattr(base_n, "free_symbols", None):
                    val_b = abs(complex(sp.N(base_n, 15)))
                    if not math.isfinite(val_b):
                        raise ValueError("Base no finita en potencia.")
                    if val_b > 1.0 and val_e * math.log2(max(val_b, 1.000001)) > 14_000:
                        raise ValueError("Potencia numérica demasiado grande.")

    _validar_nodo_seguro(arbol)

    return parse_expr(
        entrada_str,
        transformations=transformaciones,
        global_dict=dict(_SAFE_GLOBALS),
        local_dict=local_dict,
    )


def evaluar_numerico(matriz_sp):
    """
    Convierte una matriz de SymPy puramente numérica real a NumPy (float64).
    Retorna None si contiene variables libres o números complejos.
    """
    if matriz_sp.free_symbols or matriz_sp.has(sp.I):
        return None
    try:
        return np.array(matriz_sp.tolist(), dtype=np.float64)
    except Exception:
        return None


def calcular_con_limite(func, args=(), kwargs=None, timeout=10):
    """Ejecuta una función de SymPy con límite de tiempo usando un hilo trabajador."""
    if kwargs is None:
        kwargs = {}
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    futuro = executor.submit(func, *args, **kwargs)
    try:
        return futuro.result(timeout=timeout)
    except concurrent.futures.TimeoutError:
        executor.shutdown(wait=False, cancel_futures=True)
        raise TimeoutError(
            "El cálculo matemático superó el tiempo máximo de " + str(timeout) + " segundos. "
            "Simplifique la expresión o evalúela numéricamente."
        )
    except Exception as e:
        executor.shutdown(wait=False, cancel_futures=True)
        raise e
    finally:
        executor.shutdown(wait=False)


def parsear_base_matricial(texto: str, dim: int):
    """
    Convierte una cadena de vectores como '[1, 0], [0, 1]' en una matriz de base por columnas.
    Lanza ValueError si el formato, la dimensión o la independencia lineal fallan.
    """
    if not texto or not texto.strip():
        return sp.eye(dim)
    bloques = re.findall(r"\[(.*?)\]", texto)
    if not bloques:
        raise ValueError("Formato inválido: encierre cada vector entre corchetes, por ejemplo [1, 0], [0, 1].")
    if len(bloques) != dim:
        raise ValueError("Se requieren exactamente " + str(dim) + " vectores para formar la base (ingresaste " + str(len(bloques)) + ").")

    filas = []
    for idx, b in enumerate(bloques):
        partes = [p.strip() for p in b.split(",") if p.strip()]
        if len(partes) != dim:
            raise ValueError("El vector " + str(idx + 1) + " tiene " + str(len(partes)) + " componentes, pero debe tener " + str(dim) + ".")
        vec_parsed = []
        for c in partes:
            expr = parse_seguro(c, local_dict={"i": sp.I, "j": sp.I, "I": sp.I})
            if expr is None or not isinstance(expr, sp.Expr):
                raise ValueError("Componente inválida '" + str(c) + "' en el vector " + str(idx + 1) + ".")
            vec_parsed.append(expr)
        filas.append(vec_parsed)

    M_base = sp.Matrix(filas).T
    if sp.simplify(M_base.det()) == 0:
        raise ValueError("Los vectores ingresados son linealmente dependientes (Determinante = 0): no forman una base.")
    return M_base


def latex_identificador(nombre) -> str:
    """Formatea un identificador de usuario de forma segura para KaTeX (evita Double subscript con múltiples '_')."""
    txt = str(nombre).strip()
    if not txt:
        return r"\text{obj}"
    seguro = (
        txt.replace("\\", "")
        .replace("{", "")
        .replace("}", "")
        .replace("$", "")
        .replace("_", r"\_")
        .replace("^", r"\^{}")
        .replace("%", r"\%")
        .replace("&", r"\&")
        .replace("#", r"\#")
    )
    return r"\text{" + seguro + "}"
