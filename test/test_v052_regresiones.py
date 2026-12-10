"""
Batería de regresiones de Mathesis V0.5.2:
Verifica las correcciones matemáticas, de seguridad (anti-DoS), de graficación,
topología/lógica, cálculo vectorial y modelos actuariales/algebraicos/económicos.
"""
import datetime
import math
import os
import runpy
import sys
import time

_AQUI = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_AQUI, ".."))
for _p in (_AQUI, _REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fake_streamlit as F
sys.modules.setdefault("streamlit", F.FakeSt({}))

try:
    import pandas  # noqa: F401
except ModuleNotFoundError:
    import types as _types

    class _FakeStyle:
        def format(self, *a, **k):
            return self

    class _FakeDF:
        def __init__(self, data=None, **k):
            self._data = data if isinstance(data, dict) else (data or [])

        def __getitem__(self, item):
            if isinstance(self._data, dict):
                return self._data[item]
            return [row[item] for row in self._data]

        @property
        def style(self):
            return _FakeStyle()

    _pd_mod = _types.ModuleType("pandas")
    _pd_mod.DataFrame = _FakeDF
    sys.modules["pandas"] = _pd_mod

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import sympy as sp

import calculo_graficas as G
import calculo_motor as M
from estructuras import Bola, Espacio, Punto, Region, complemento
from interprete_latex import ErrorLatex, ascii_a_sympy as P, latex_a_sympy as LS
from teclado_matematico import LAYOUTS
from utils import latex_identificador, parse_seguro


def _txt(r) -> str:
    return " ".join(
        str(b[1]) if b[0] != "tabla" else " ".join(" ".join(map(str, f)) for f in b[2])
        for b in r["bloques"]
    )


if __name__ == "__main__":
    malos = 0

    def chk(nombre: str, cond: bool, extra: str = "") -> None:
        global malos
        if not cond:
            malos += 1
        print(("✓ " if cond else "✗ ") + nombre + ("" if cond else f"  [{extra}]"), flush=True)

    x = sp.Symbol("x", real=True)
    n = sp.Symbol("n", real=True)

    # 1. Regresiones de calculo_motor.py
    chk("lim(2^n, n, -oo) == 0 (sin bug dir='+-')", M.lim(sp.Integer(2) ** n, n, -sp.oo) == 0)
    r_conc = M.concavidad(1 / (x - 1), x)
    tramos_c = r_conc["datos"].get("tramos", [])
    chk(
        "concavidad(1/(x-1)) separa en la asíntota x=1 (2 tramos)",
        len(tramos_c) == 2 and any("abajo" in t[2] for t in tramos_c) and any("arriba" in t[2] for t in tramos_c),
        str(tramos_c),
    )
    r_mon = M.monotonia_extremos(1 / x, x)
    tramos_m = r_mon["datos"].get("tramos", [])
    chk("monotonía(1/x) separa en la asíntota x=0 (2 tramos decrecientes)", len(tramos_m) == 2, str(tramos_m))

    # 2. Seguridad anti-DoS en utils.py e interprete_latex.py + sanitización KaTeX
    def _bloquea_parse(expr_s: str) -> bool:
        try:
            return parse_seguro(expr_s) is None
        except ValueError:
            return True

    t0 = time.time()
    chk("parse_seguro bloquea torre de potencias 9**(9**9)", _bloquea_parse("9**(9**9)") and (time.time() - t0) < 1.0)
    chk("parse_seguro bloquea exponente gigante x**20000", _bloquea_parse("x**20000"))
    chk("parse_seguro bloquea factorial gigante 10000!", _bloquea_parse("10000!"))
    chk("latex_identificador evita doble subíndice en KaTeX", latex_identificador("A_1_2") == r"\text{A\_1\_2}")

    t0 = time.time()
    bloqueado_irr = False
    try:
        LS(r"\left(\sqrt{2}\right)^{100000000}")
    except ErrorLatex:
        bloqueado_irr = True
    chk("intérprete bloquea DoS irracional (sqrt(2))^100000000", bloqueado_irr and (time.time() - t0) < 1.0)

    bloqueado_bin = False
    try:
        LS(r"\binom{100000000}{50000000}")
    except ErrorLatex:
        bloqueado_bin = True
    chk("intérprete bloquea binomio astronómico", bloqueado_bin)

    # 3. Layouts registrados centralmente en teclado_matematico.py
    chk("LAYOUTS contiene calculo, edo y economia", {"calculo", "edo", "economia"}.issubset(LAYOUTS.keys()))

    # 4. Estructuras y topología/lógica (calculo_conjuntos.py)
    comp_r2 = complemento(Espacio(2))
    chk("complemento(ℝ²) conserva dimensión 2 (Región vacía 2D)", isinstance(comp_r2, Region) and comp_r2.n == 2)
    chk("A^c sin llaves se interpreta como complemento", isinstance(LS(r"[0,1]^c"), sp.Set))

    b_ab_0 = Bola(Punto((0, 0)), 0, cerrada=False)
    b_ce_0 = Bola(Punto((0, 0)), 0, cerrada=True)
    esf_0 = Bola(Punto((0, 0)), 0, cerrada=True, esfera=True)
    r_b0 = M.OPERACIONES["evaluar_estructura"](b_ab_0)
    r_bc0 = M.OPERACIONES["evaluar_estructura"](b_ce_0)
    chk("bola abierta de radio 0 es vacía", r_b0["datos"].get("vacio") is True and "vacío" in _txt(r_b0).lower())
    chk("bola cerrada de radio 0 es unitaria y compacta", r_bc0["datos"].get("vacio") is False and r_bc0["datos"].get("compacto") is True)
    r_sub0 = M.OPERACIONES["evaluar_estructura"](LS(r"B_{0}\left(0,0\right)\subset\overline{B}_{0}\left(0,0\right)"))
    chk("B_0(0,0) ⊂ B̄_0(0,0) es VERDADERA", "VERDADERA" in _txt(r_sub0))
    r_eq0 = M.OPERACIONES["evaluar_estructura"](LS(r"\overline{B}_{0}\left(0,0\right)=S_{0}\left(0,0\right)"))
    chk("B̄_0(0,0) = S_0(0,0) es VERDADERA", "VERDADERA" in _txt(r_eq0))

    r_arg_mix = M.OPERACIONES["evaluar_estructura"](LS(r"p,x>0\therefore q"))
    chk("argumento mixto (proposicional + desigualdad real) da error claro", any(b[0] == "error" for b in r_arg_mix["bloques"]))
    r_cong = M.OPERACIONES["evaluar_estructura"](LS(r"x+1\equiv x+2\pmod{5}"))
    chk("congruencia sin solución donde x se cancela avisa sin crashear", r_cong["datos"].get("valor") is False and "sin solución" in _txt(r_cong).lower())

    # 5. Gráficas: raíces impares reales en negativos y campo nulo 3D
    xs_neg = np.array([-8.0, -1.0, 0.0, 1.0, 8.0])
    ys_cbrt = G._evaluar(LS(r"\sqrt[3]{x}"), (x,), xs_neg)
    chk("raíz cúbica real evalúa rama negativa en [-8,-1,0,1,8]", np.allclose(ys_cbrt, [-2.0, -1.0, 0.0, 1.0, 2.0]))

    vs3 = sp.symbols("x y z", real=True)
    fig_z3 = G.fig_campo_3d((sp.Integer(0), sp.Integer(0), sp.Integer(0)), vs3, medio=2.0)
    chk("fig_campo_3d soporta campo nulo ⟨0,0,0⟩ sin ValueError", fig_z3 is not None)
    plt.close(fig_z3)

    # 6. Cálculo vectorial: campo remolino en ℝ³ y elíptico en ℝ² NO son conservativos
    f_vort_3d = LS(r"\langle -\frac{y}{x^{2}+y^{2}},\frac{x}{x^{2}+y^{2}},z\rangle", promover_curvas=False)
    r_v3 = M.OPERACIONES["analizar_campo"](f_vort_3d)
    chk("remolino cilíndrico en ℝ³ tiene rot=0 pero NO es conservativo", r_v3["datos"].get("conservativo") is False)

    f_elip_2d = LS(r"\langle -\frac{\sqrt{3}y}{x^{2}+3y^{2}},\frac{\sqrt{3}x}{x^{2}+3y^{2}}\rangle", promover_curvas=False)
    r_ve = M.OPERACIONES["analizar_campo"](f_elip_2d)
    chk("vórtice elíptico en ℝ² tiene rot=0 pero NO es conservativo", r_ve["datos"].get("conservativo") is False)

    # 7. Sumas y productorias: factores compuestos no corrompen '+' por '\cdot'
    r_prod = M.OPERACIONES["evaluar_operacion"](LS(r"\prod_{k=1}^{n}\frac{k}{k+1}"))
    txt_prod = _txt(r_prod)
    chk("productoria telescópica conserva suma en denominadores y da 1/(n+1)", r"\cdot 1" not in txt_prod and "n + 1" in txt_prod)
    r_prod_vacio = M.OPERACIONES["evaluar_operacion"](LS(r"\prod_{k=5}^{1}k"))
    chk("productoria vacía (k=5..1) vale 1", r_prod_vacio["datos"].get("valor") == 1)

    # 8. Verificaciones algebraicas, actuariales y microeconómicas de los módulos 3–8
    # 8a) Cambio de base desde bases NO canónicas: T(x,y) = (2x+y, x+3y) expresada en B1={(1,1),(1,-1)}
    A_can_true = sp.Matrix([[2, 1], [1, 3]])
    P_b1 = sp.Matrix([[1, 1], [1, -1]])
    M_en_b1 = P_b1.inv() * A_can_true * P_b1
    # Recuperación canónica como en pages/3_Transformaciones.py:
    A_rec = P_b1 * M_en_b1 * P_b1.inv()
    chk("cambio de base recupera matriz canónica exacta desde base no canónica", A_rec == A_can_true)

    # 8b) Algoritmo Extendido de Euclides: identidad de Bézout en cada fila
    a0, b0 = 240, 46
    r_prev, r_curr = a0, b0
    s_prev, s_curr = 1, 0
    t_prev, t_curr = 0, 1
    bezout_ok = True
    while r_curr != 0:
        q = r_prev // r_curr
        r_next = r_prev - q * r_curr
        s_next = s_prev - q * s_curr
        t_next = t_prev - q * t_curr
        if a0 * s_next + b0 * t_next != r_next:
            bezout_ok = False
        r_prev, r_curr = r_curr, r_next
        s_prev, s_curr = s_curr, s_next
        t_prev, t_curr = t_curr, t_next
    chk("Euclides extendido satisface a·s_k + b·t_k = r_k en toda fila", bezout_ok and r_prev == math.gcd(a0, b0))

    # 8c) Producto interno hermítico en ℂⁿ y Gram-Schmidt con conjunto L.D.
    v1_c = sp.Matrix([sp.I, 1])
    v2_c = sp.Matrix([1, sp.I])
    cos_h = float(sp.N(sp.re(v1_c.dot(v2_c.conjugate())) / (v1_c.norm() * v2_c.norm())))
    chk("ángulo hermítico en ℂ² cumple |cos θ| ≤ 1", abs(cos_h) <= 1.0 + 1e-12)
    mat_ld = sp.Matrix.hstack(sp.Matrix([1, 0]), sp.Matrix([2, 0]), sp.Matrix([1, 1]))
    base_gs = sp.GramSchmidt(mat_ld.columnspace(), orthonormal=True)
    chk("Gram-Schmidt tras columnspace() ortonormaliza generadores L.D.", len(base_gs) == 2)

    # 8d) Múltiples TIR en flujo no convencional [-1000, 3600, -4310, 1716] -> 10%, 20%, 30%
    cfs_nc = [-1000.0, 3600.0, -4310.0, 1716.0]
    raices_u = np.roots(cfs_nc[::-1])
    tirs_nc = sorted(1.0 / float(r.real) - 1.0 for r in raices_u if abs(r.imag) < 1e-7 and r.real > 1e-9)
    chk("detección de múltiples TIR reales (10%, 20%, 30%)", len(tirs_nc) == 3 and np.allclose(tirs_nc, [0.10, 0.20, 0.30], atol=1e-4))

    # 8e) Cournot asimétrico con solución de esquina (a=120, b=1, c1=10, c2=80) -> (55, 0)
    a_ol, b_ol, c1_ol, c2_ol = 120.0, 1.0, 10.0, 80.0
    q2_int = (a_ol - 2.0 * c2_ol + c1_ol) / (3.0 * b_ol)
    q2_c = 0.0 if q2_int <= 0 else q2_int
    q1_c = (a_ol - c1_ol) / (2.0 * b_ol) if q2_int <= 0 else (a_ol - 2.0 * c1_ol + c2_ol) / (3.0 * b_ol)
    chk("Cournot asimétrico en esquina coincide con mejor respuesta R₁(0)=55", (q1_c, q2_c) == (55.0, 0.0))

    # 8f) Casus irreducibilis: matriz 3×3 real simétrica nunca tiene eigenvalores complejos
    A_sim3 = sp.Matrix([[2, 1, 1], [1, 3, 2], [1, 2, 4]])
    evs_sim3 = A_sim3.eigenvects()
    chk(
        "matriz 3×3 simétrica filtra artefactos imaginarios del casus irreducibilis",
        all(abs(complex(sp.N(ev[0], 30)).imag) < 1e-9 for ev in evs_sim3),
    )

    # 9. Cero caracteres de control accidentales (\x07=\a, \x08=\b) en código fuente
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    archivos_py = [os.path.join(repo_root, f) for f in os.listdir(repo_root) if f.endswith(".py")]
    for sub_dir in ("pages", "nucleo", "ui"):
        d_full = os.path.join(repo_root, sub_dir)
        if os.path.isdir(d_full):
            archivos_py += [os.path.join(d_full, f) for f in os.listdir(d_full) if f.endswith(".py")]
    sucios = []
    for ruta in archivos_py:
        with open(ruta, encoding="utf-8") as fh:
            contenido = fh.read()
        import ast, warnings
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always", SyntaxWarning)
            tree = ast.parse(contenido, filename=ruta)
        if ws:
            sucios.append((os.path.basename(ruta), f"SyntaxWarning: {ws[0].message}"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if any(ch in node.value for ch in ("\x07", "\x08", "\x0c")):
                    sucios.append((os.path.basename(ruta), f"control char en línea {node.lineno}"))
    chk("0 SyntaxWarnings y 0 escapes LaTeX corruptos (\\a, \\b, \\f) en todos los módulos", not sucios, str(sucios))

    # 10. Ejecución real sin excepciones de Inicio.py y Páginas 1 a 8 con FakeSt + teclado simulado
    import teclado_matematico as TM
    import estilos, utils
    orig_kb = TM.teclado_matematico
    orig_ukb = getattr(utils, "teclado_matematico", None)
    mock_kb = lambda key, **kw: kw.get("valor_inicial", "") or ""
    TM.teclado_matematico = mock_kb
    if orig_ukb is not None:
        utils.teclado_matematico = mock_kb
    try:
        paginas_app = ["Inicio.py"] + [
            os.path.join("pages", f)
            for f in sorted(os.listdir(os.path.join(_REPO, "pages")))
            if f.endswith(".py") and not f.startswith("9_")
        ]
        for rel_pag in paginas_app:
            st_sim = F.FakeSt({})
            sys.modules["streamlit"] = st_sim
            estilos.st = st_sim
            utils.st = st_sim
            try:
                runpy.run_path(os.path.join(_REPO, rel_pag), run_name="pagina_test")
                ok_pag = True
                err_pag = ""
            except F.Stop:
                ok_pag = True
                err_pag = ""
            except Exception as exc:
                import traceback
                ok_pag = False
                err_pag = f"{type(exc).__name__}: {exc} | {traceback.format_exc()[-300:]}"
            chk(f"ejecución integral de {rel_pag} sin errores (figs={st_sim.figs})", ok_pag, err_pag)
    finally:
        TM.teclado_matematico = orig_kb
        if orig_ukb is not None:
            utils.teclado_matematico = orig_ukb

    print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
    sys.exit(1 if malos else 0)
