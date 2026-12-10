"""
Corre TODAS las baterías de pruebas de Mathesis (compatible con Linux, macOS y Windows).

    python tests/correr_pruebas.py                  (desde la raíz del repositorio)
    python tests/correr_pruebas.py rapido           (omite las dos más lentas: test_pagina y test_guia)
    python tests/correr_pruebas.py RUTA/AL/REPO     (especificando ruta explícita al repositorio)

Necesita: sympy, numpy, scipy, matplotlib, mpmath (los de requirements.txt). NO necesita levantar servidor Streamlit:
las pruebas de interfaz usan un entorno Streamlit simulado (fake_streamlit.py) que ejecuta de verdad el código de las páginas.
"""
import os
import re
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

aqui = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
rapido = "rapido" in args
rutas = [a for a in args if a != "rapido"]
repo = os.path.abspath(rutas[0]) if rutas else os.path.abspath(os.path.join(aqui, ".."))

if not os.path.exists(os.path.join(repo, "calculo_motor.py")):
    sys.exit(f"No encuentro calculo_motor.py en {repo}: pasa la ruta de la carpeta del repositorio.")

BATERIAS = [
    "test_leibniz",
    "test_interprete",
    "test_estructuras",
    "test_parser_estructuras",
    "test_lectura_estructuras",
    "test_motor_a",
    "test_motor_b",
    "test_motor_c",
    "test_seguro",
    "test_conjuntos_a",
    "humo_b",
    "test_sumas",
    "test_curvas",
    "test_integrales_multiples",
    "test_vectorial_a",
    "test_vectorial_b",
    "test_guia_flujo",
    "test_v052_regresiones",
    "test_probabilidad_actuarial",
] + ([] if rapido else ["test_pagina", "test_guia"])

env = dict(os.environ, PYTHONPATH=os.pathsep.join([repo, aqui]), PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
malas = []
print(f"{'batería':28}{'resultado':44}{'tiempo':>8}")
for b in BATERIAS:
    t0 = time.time()
    try:
        proc = subprocess.run(
            [sys.executable, "-X", "utf8", "-u", b + ".py"],
            cwd=aqui,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
        )
        out = proc.stdout + ("\n" + proc.stderr if proc.returncode != 0 else "")
    except subprocess.TimeoutExpired:
        proc = None
        out = "TIMEOUT"
    m = re.findall(r"(RESULTADO:[^\n]*|\d+/\d+ pasan|EJEMPLOS:[^\n]*)", out)
    linea = (m[-1] if m else "(sin resultado)").strip()
    ok = (proc is not None and proc.returncode == 0) and (("TODO OK" in linea) or re.match(r"(\d+)/\1 pasan", linea) is not None)
    if not ok:
        malas.append(b)
    print(f"{('✓ ' if ok else '✗ ') + b:28}{linea[:42]:44}{time.time() - t0:7.1f}s")
    if not ok:
        for ln in out.strip().splitlines()[-12:]:
            print("    ", ln)
print("\nTODO EN VERDE ✅" if not malas else f"\nCON PROBLEMAS ❌: {', '.join(malas)}")
sys.exit(1 if malas else 0)
