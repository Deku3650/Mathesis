"""Cada ejemplo de la guía de uso debe entenderse y calcularse SIN error en la página real."""
import time
from test_pagina import correr, texto
from guia_ejemplos import todos_los_ejemplos, EJEMPLOS, TEMAS
EXTRA = {
    "Implícita": ({"calc_rel_modo": "Derivación implícita (dy/dx, ∂z/∂x…)", "imp_pt": ""}, {}),
    "Cadena": ({"calc_sec_2": "∂ Derivadas", "calc_der_2": "Regla de la cadena", "calc_cad_x": "t^2", "calc_cad_y": "t^3"}, {}),
    "Línea": ({"curva_il_modo": "Campo vectorial:  ∫ F·dr  (trabajo, circulación)"}, {"curva_il_campo": r"\langle -y,x\rangle"}),
    "Derivadas": ({"calc_sec_2": "∂ Derivadas"}, {}),
    "Extremos": ({"calc_sec_2": "⛰️ Extremos"}, {}),
}
if __name__ == "__main__":
    malos = 0; n = 0
    for tema, ej in todos_los_ejemplos():
        n += 1; t0 = time.time()
        resp, tec = EXTRA.get(ej.get("seccion"), ({}, {}))
        est, st = correr(ej["latex"], resp, tec)
        errores = [t for k, t in st.log if k == "error"]
        ok = est == "ok" and not errores and len(st.log) > 3
        malos += (not ok)
        print(("✓ " if ok else "✗ ") + f"[{tema[:22]:22}] {ej['titulo'][:48]:50}{time.time()-t0:5.1f}s" + ("" if ok else f"\n      estado={est[:200]} errores={errores[:2]}"))
    print(f"\nEJEMPLOS: {n - malos}/{n} se entienden y se calculan sin error")
    print("RESULTADO:", "TODO OK" if not malos else f"{malos} ejemplo(s) con problemas")

