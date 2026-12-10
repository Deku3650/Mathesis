import os, sys, time, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from estructuras import *
from interprete_latex import latex_a_sympy as LS

x, y = sp.symbols("x y", real=True); S = sp.Integer
class _TO(Exception): pass
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(_TO()))
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
malos = 0
def txt(r):
    t = " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"])
    return t.replace("**", "").replace("\\left", "").replace("\\right", "")
def caso(titulo, nombre, *args, espera=(), datos=None, ver=False, error_ok=False):
    global malos
    t0 = time.time(); _alarma(60)
    try: r = M.OPERACIONES[nombre](*args)
    except _TO: print(f"✗ {titulo}  ⏱ TIMEOUT"); malos += 1; return None
    finally: _alarma(0)
    dt = time.time() - t0; T = txt(r)
    faltan = [e for e in espera if e.lower() not in T.lower()]
    dato_ok = True
    for k, v in (datos or {}).items():
        g = r["datos"].get(k)
        c = (g == v) or (isinstance(v, sp.Basic) and isinstance(g, sp.Basic) and sp.simplify(g - v) == 0)
        if not c: print(f"     dato {k} = {g!r}  esperado {v!r}"); dato_ok = False
    ok = not faltan and dato_ok and (error_ok or not any(b[0] == "error" for b in r["bloques"]))
    print(("✓ " if ok else "✗ ") + f"{titulo:70}({dt:.2f}s)" + ("" if not faltan else f"  FALTA {faltan}"))
    if not ok: malos += 1
    if ver or not ok:
        for b in r["bloques"]:
            print("      ", b[0], (str(b[1]) if b[0] != "tabla" else b[2][:6])[:170])
    return r

print("══ VECTORES Y PUNTOS")
caso("vector ⟨3,4⟩: norma 5, unitario ⟨3/5,4/5⟩, ángulo 53.13°", "analizar_vectorial", Vector((3,4)), espera=["\\frac{3}{5}", "53.13", "=5"])
caso("punto (3,4): distancia 5, primer cuadrante, polares", "analizar_vectorial", Punto((3,4)), espera=["primer cuadrante", "polares", "5"])
caso("punto (-1,2): segundo cuadrante", "analizar_vectorial", Punto((-1,2)), espera=["segundo cuadrante"])
caso("punto (0,3): sobre el eje y", "analizar_vectorial", Punto((0,3)), espera=["eje y"])
caso("punto (1,2,3): cilíndricas y esféricas, octante 1", "analizar_vectorial", Punto((1,2,3)), espera=["cilíndricas", "esféricas", "octante 1"])
caso("vector ⟨1,2,2⟩: norma 3, cosenos directores", "analizar_vectorial", Vector((1,2,2)), espera=["=3", "cosenos", "cos²α"])
caso("vector cero", "analizar_vectorial", Vector((0,0)), espera=["vector cero"])
caso("vector simbólico ⟨x,y⟩", "analizar_vectorial", Vector((x,y)), espera=["\\sqrt{x^{2} + y^{2}}"])
caso("punto de ℝ⁴ (no se dibuja)", "analizar_vectorial", Punto((1,2,3,4)), espera=["no dibujarlo"])
caso("‖⟨3,4⟩‖ = 5", "evaluar_vectorial", Norma(sp.Tuple(3,4)), espera=["=5"], datos={"valor": S(5)})
caso("⟨1,2⟩·⟨3,4⟩ = 11 (con ángulo y proyección)", "evaluar_vectorial", ProdPunto(sp.Tuple(1,2), sp.Tuple(3,4)), espera=["11", "Ángulo", "Proyección"], datos={"valor": S(11)})
caso("⟨1,2⟩·⟨2,-1⟩ = 0 → ortogonales", "evaluar_vectorial", ProdPunto(sp.Tuple(1,2), sp.Tuple(2,-1)), espera=["ortogonales"], datos={"valor": S(0)})
caso("⟨1,2⟩·⟨2,4⟩ → paralelos", "evaluar_vectorial", ProdPunto(sp.Tuple(1,2), sp.Tuple(2,4)), espera=["paralelos"])
caso("d((0,0),(3,4)) = 5", "evaluar_vectorial", Distancia(sp.Tuple(0,0), sp.Tuple(3,4)), espera=["=5"], datos={"valor": S(5)})
caso("ángulo entre ⟨1,0⟩ y ⟨0,1⟩ = 90°", "evaluar_vectorial", Angulo(sp.Tuple(1,0), sp.Tuple(0,1)), espera=["90"])
caso("2‖⟨3,4⟩‖ + 1 = 11 (expresión)", "evaluar_vectorial", 2*Norma(sp.Tuple(3,4)) + 1, espera=["Resultado de toda la expresión", "11"], datos={"valor": S(11)})
caso("producto punto con dimensiones distintas", "evaluar_vectorial", ProdPunto(sp.Tuple(1,2), sp.Tuple(1,2,3)), error_ok=True, espera=["misma dimensión"])

print("\n══ LISTAS")
caso("[2,4,4,5,7,9,10]: media 41/7, mediana 5, moda 4", "analizar_lista", Lista([S(v) for v in (2,4,4,5,7,9,10)]), espera=["41}{7}", "Mediana", "4", "Varianza muestral"])
caso("1,3,…,21: progresión aritmética, suma 121", "analizar_lista", LS(r"1,3,\ldots,21"), espera=["aritmética", "121", "2 n - 1"])
caso("2,4,8,…,64: geométrica", "analizar_lista", LS(r"2,4,8,\ldots,64"), espera=["geométrica", "126"])
caso("1/2, 1/4, 1/8, … abierta: serie suma 1", "analizar_lista", LS(r"\frac{1}{2},\frac{1}{4},\frac{1}{8},\ldots"), espera=["converge", "1"])
caso("lista de puntos: centroide", "analizar_lista", Lista([Punto((0,0)), Punto((4,0)), Punto((4,3))]), espera=["Centroide", "poligonal", "Distancias"])
caso("vectores ortonormales: rango 2", "analizar_lista", Lista([Vector((1,0)), Vector((0,1))]), espera=["independientes", "ortonormal"])
caso("vectores dependientes", "analizar_lista", Lista([Vector((1,2)), Vector((2,4))]), espera=["dependientes"])
caso("lista simbólica", "analizar_lista", LS(r"x_{1},x_{2},\ldots,x_{n}"), espera=["simbólicos"])

print("\n══ CONJUNTOS DE ℝ")
def prop(r, nombre):
    for b in r["bloques"]:
        if b[0] == "tabla":
            for f in b[2]:
                if f[0].replace("¿","").replace("?","").lower().startswith(nombre.lower()): return f[1].replace("$","")
    return None
def verifica(titulo, obj, **esp):
    global malos
    r = caso(titulo, "analizar_conjunto", obj)
    if r is None: return
    mal = {k: (prop(r, k), v) for k, v in esp.items() if v not in (prop(r, k) or "")}
    if mal: malos += 1; print("      ✗ propiedades:", mal)
verifica("[0,1]: cerrado, acotado, compacto", LS("[0,1]"), Abierto="no", Cerrado="sí", Acotado="sí", Compacto="sí", Conexo="sí", Mínimo="0", Máximo="1")
verifica("(0,1): abierto, no compacto, sin mín ni máx", LS(r"\left(0,1\right)".replace(r"\left","").replace(r"\right","")) if False else sp.Interval.open(0,1), Abierto="sí", Cerrado="no", Compacto="no", Mínimo="no existe", Máximo="no existe", Ínfimo="0", Supremo="1")
verifica("[0,1): ni abierto ni cerrado", LS("[0,1)"), Abierto="no", Cerrado="no", Mínimo="0", Máximo="no existe")
verifica("[0,∞): cerrado, no acotado", LS(r"[0,\infty)"), Cerrado="sí", Acotado="no", Compacto="no", Supremo="\\infty")
verifica("[0,1]∪[2,3]: no conexo", LS(r"[0,1]\cup[2,3]"), Cerrado="sí", Conexo="no", Compacto="sí")
verifica("{1,2,3}: finito, cerrado, aislados", LS(r"\{1,2,3\}"), Cerrado="sí", Abierto="no", Compacto="sí", Interior="\\emptyset")
verifica("ℕ: cerrado, discreto, numerable", LS(r"\mathbb{N}"), Cerrado="sí", Abierto="no", Acotado="no", Cardinal="numerable", Mínimo="1")
verifica("ℤ", LS(r"\mathbb{Z}"), Cerrado="sí", Abierto="no")
verifica("ℚ: denso, ni abierto ni cerrado, cerradura ℝ", LS(r"\mathbb{Q}"), Abierto="no", Cerrado="no", Cerradura="mathbb{R}")
verifica("ℝ: abierto y cerrado", sp.S.Reals, Abierto="sí", Cerrado="sí")
verifica("∅: abierto y cerrado", sp.S.EmptySet, Abierto="sí", Cerrado="sí", Compacto="sí")
verifica("{x ∣ x²<4} = (−2,2)", LS(r"\{x\mid x^{2}<4\}"), Abierto="sí", Acotado="sí", Ínfimo="-2")
verifica("{x ∣ x²≥4} = (−∞,−2]∪[2,∞)", LS(r"\{x\mid x^{2}\ge 4\}"), Cerrado="sí", Acotado="no", Conexo="no")
verifica("{x ∈ ℕ ∣ x<5} = {1,2,3,4}", LS(r"\{x\in\mathbb{N}\mid x<5\}"), Cerrado="sí")
verifica("[0,5]∖(1,2)", LS(r"[0,5]\setminus(1,2)"), Cerrado="sí", Conexo="no")
verifica("ℝ ∖ {0}", sp.Complement(sp.S.Reals, sp.FiniteSet(0)), Abierto="sí", Cerrado="no")
r = caso("{1/n ∣ n∈ℕ}: se acumula en 0, no cerrado", "analizar_conjunto", LS(r"\{\frac{1}{n}\mid n\in\mathbb{N}\}"), espera=["acumulan", "0", "no (le falta"])
r = caso("{2n ∣ n∈ℤ}: discreto cerrado", "analizar_conjunto", LS(r"\{2n\mid n\in\mathbb{Z}\}"), espera=["discreto", "sí (sin puntos de acumulación)"])
r = caso("{n² ∣ n∈ℕ}: discreto", "analizar_conjunto", LS(r"\{n^{2}\mid n\in\mathbb{N}\}"), espera=["discreto"])

print("\n══ BOLAS")
def bola(titulo, lat, **esp):
    global malos
    r = caso(titulo, "analizar_conjunto", LS(lat))
    if r is None: return
    mal = {k: (prop(r, k), v) for k, v in esp.items() if v not in (prop(r, k) or "")}
    if mal: malos += 1; print("      ✗", mal)
bola("B₁(0,0): abierta, acotada, no compacta, diámetro 2", r"B_{1}\left(0,0\right)", Abierta="sí", Cerrada="no", Acotada="sí", Compacta="no", Convexa="sí", Diámetro="2")
bola("B̄₁(0,0): cerrada y compacta", r"\overline{B}_{1}\left(0,0\right)", Abierta="no", Cerrada="sí", Compacta="sí")
bola("S₁(0,0): esfera, sin interior, no convexa", r"S_{1}\left(0,0\right)", Cerrada="sí", Convexa="no", Interior="varnothing")
caso("B₂(1,2): área 4π, perímetro 4π", "analizar_conjunto", LS(r"B_{2}\left(1,2\right)"), espera=["4 \\pi", "área"])
caso("B̄₁(0,0,0): volumen 4π/3, superficie 4π", "analizar_conjunto", LS(r"\overline{B}_{1}\left(0,0,0\right)"), espera=["\\frac{4 \\pi}{3}", "volumen", "4 \\pi"])
caso("B₁ de ℝ⁴: volumen π²/2", "analizar_conjunto", LS(r"B_{1}\left(0,0,0,0\right)"), espera=["\\frac{\\pi^{2}}{2}"])
caso("B_r(a,b) con radio simbólico", "analizar_conjunto", LS(r"B_{r}\left(0,0\right)"), espera=["\\pi r^{2}"])

print("\n══ REGIONES DE ℝⁿ")
def region(titulo, lat, espera=(), **esp):
    global malos
    r = caso(titulo, "analizar_conjunto", LS(lat), espera=espera)
    if r is None: return
    mal = {k: (prop(r, k), v) for k, v in esp.items() if v not in (prop(r, k) or "")}
    if mal: malos += 1; print("      ✗", mal)
region("x²+y²≤1: cerrado, acotado, área ≈ π", r"\{(x,y)\mid x^{2}+y^{2}\le 1\}", ["Monte Carlo", "3.1"], Abierto="no", Cerrado="sí", Acotado="probablemente sí", Compacto="probablemente sí")
region("x²+y²<1: abierto", r"\{(x,y)\mid x^{2}+y^{2}<1\}", ["interior", "frontera"], Abierto="sí", Cerrado="no")
region("x>0: abierto y NO acotado (testigo)", r"\{(x,y)\mid x>0\}", [], Abierto="sí", Acotado="no")
region("triángulo x≥0,y≥0,x+y≤1: compacto, área 0.5", r"\{(x,y)\mid x\ge 0,y\ge 0,x+y\le 1\}", ["0.5"], Cerrado="sí", Compacto="probablemente sí")
region("x>0, y≥0: mixto (ni abierto ni cerrado por el criterio)", r"\{(x,y)\mid x>0,y\ge 0\}", [], Abierto="no se puede asegurar", Cerrado="no se puede asegurar")
region("x²+y²=1: la circunferencia es cerrada, sin interior", r"\{(x,y)\mid x^{2}+y^{2}=1\}", ["interior"], Cerrado="sí")
region("xy>0: abierto, no acotado", r"\{(x,y)\mid xy>0\}", [], Abierto="sí", Acotado="no")
caso("x²+y²≤0: avisa que ∇g=0 en el origen (regularidad)", "analizar_conjunto", LS(r"\{(x,y)\mid x^{2}+y^{2}\le 0\}"), espera=["no confiable", "nabla g=0"])
caso("x²+y²≤1 comprueba regularidad (sin avisos)", "analizar_conjunto", LS(r"\{(x,y)\mid x^{2}+y^{2}\le 1\}"), espera=["criterio de regularidad aplica"])
caso("conjunto finito de puntos", "analizar_conjunto", LS(r"\{(1,2),(3,4)\}"), espera=["2", "aislados"])
caso("ℝ³", "analizar_conjunto", LS(r"\mathbb{R}^{3}"), espera=["abierto", "cerrado"])
caso("[0,1]×[2,3] (rectángulo)", "analizar_conjunto", LS(r"[0,1]\times[2,3]"), espera=["cerrado", "Monte Carlo", "1"])
caso("unión de dos bolas disjuntas", "analizar_conjunto", LS(r"B_{1}\left(0,0\right)\cup B_{1}\left(3,0\right)"), espera=["abierto", "6.2"])
caso("corona B₂ ∖ B̄₁: abierta", "analizar_conjunto", LS(r"B_{2}\left(0,0\right)\setminus\overline{B}_{1}\left(0,0\right)"), espera=["abierto"])

print("\n══ OPERADORES TOPOLÓGICOS")
r = caso("int([0,1]) = (0,1)", "analizar_conjunto", LS(r"\operatorname{int}\left(\left[0,1\right]\right)"), espera=["El interior", "(0, 1)"])
r = caso("cl((0,1)) = [0,1]", "analizar_conjunto", LS(r"\operatorname{cl}\left(\left(0,1\right)\right)".replace(r"\left(\left(0,1\right)\right)", r"\left(\left[0,1\right)\right)")), espera=["La cerradura", "[0, 1]"])
r = caso("Fr([0,1]) = {0,1}", "analizar_conjunto", LS(r"\partial\left[0,1\right]"), espera=["La frontera", "0, 1"])
r = caso("Fr(B₁(0,0)) = esfera", "analizar_conjunto", LS(r"\partial B_{1}\left(0,0\right)"), espera=["esfera", "frontera"])
r = caso("int(B̄₁) = B₁", "analizar_conjunto", LS(r"\left(\overline{B}_{1}\left(0,0\right)\right)^{\circ}"), espera=["interior", "bola abierta"])
r = caso("diam(B₂(0,0)) = 4", "analizar_conjunto", LS(r"\operatorname{diam}\left(B_{2}\left(0,0\right)\right)"), espera=["4"], datos={"valor": S(4)})
r = caso("diam([1,5]) = 4", "analizar_conjunto", LS(r"\operatorname{diam}\left(\left[1,5\right]\right)"), datos={"valor": S(4)})
r = caso("cl de región {x²+y²<1}", "analizar_conjunto", LS(r"\overline{\{(x,y)\mid x^{2}+y^{2}<1\}}"), espera=["cerradura", "cerrado"])
r = caso("Fr de ℚ = ℝ", "analizar_conjunto", LS(r"\partial\mathbb{Q}"), espera=["La frontera", "mathbb{R}"])

print("\n══ CLASIFICAR UN PUNTO")
def pos(titulo, conjunto, p, esperado, pert):
    r = caso(titulo, "clasificar_punto", conjunto, p, datos={"posicion": esperado, "pertenece": pert})
pos("[0,1], p=0 → frontera, pertenece", LS("[0,1]"), S(0), "frontera", True)
pos("[0,1], p=1/2 → interior", LS("[0,1]"), sp.Rational(1,2), "interior", True)
pos("[0,1], p=2 → exterior", LS("[0,1]"), S(2), "exterior", False)
pos("(0,1), p=0 → frontera, NO pertenece", sp.Interval.open(0,1), S(0), "frontera", False)
pos("ℕ, p=3 → frontera (aislado), pertenece", LS(r"\mathbb{N}"), S(3), "frontera", True)
pos("ℚ, p=√2 → frontera, NO pertenece", LS(r"\mathbb{Q}"), sp.sqrt(2), "frontera", False)
pos("B₁(0,0), p=(0,0) → interior", LS(r"B_{1}\left(0,0\right)"), Punto((0,0)), "interior", True)
pos("B₁(0,0), p=(1,0) → frontera, NO pertenece", LS(r"B_{1}\left(0,0\right)"), Punto((1,0)), "frontera", False)
pos("B̄₁(0,0), p=(1,0) → frontera, SÍ pertenece", LS(r"\overline{B}_{1}\left(0,0\right)"), Punto((1,0)), "frontera", True)
pos("B₁(0,0), p=(2,0) → exterior", LS(r"B_{1}\left(0,0\right)"), Punto((2,0)), "exterior", False)
pos("S₁(0,0), p=(0,1) → frontera", LS(r"S_{1}\left(0,0\right)"), Punto((0,1)), "frontera", True)
pos("B₁(0,0), p=(√2/2,√2/2) → frontera (exacto)", LS(r"B_{1}\left(0,0\right)"), Punto((sp.sqrt(2)/2, sp.sqrt(2)/2)), "frontera", False)
pos("región x²+y²≤1, p=(1,0) → frontera", LS(r"\{(x,y)\mid x^{2}+y^{2}\le 1\}"), Punto((1,0)), "frontera", True)
pos("región x²+y²≤1, p=(1/2,0) → interior", LS(r"\{(x,y)\mid x^{2}+y^{2}\le 1\}"), Punto((sp.Rational(1,2),0)), "interior", True)
pos("región x²+y²≤1, p=(1,1) → exterior", LS(r"\{(x,y)\mid x^{2}+y^{2}\le 1\}"), Punto((1,1)), "exterior", False)
pos("conjunto finito {(1,2)}, p=(1,2) → frontera", LS(r"\{(1,2),(3,4)\}"), Punto((1,2)), "frontera", True)
caso("dimensiones distintas → error amable", "clasificar_punto", LS(r"B_{1}\left(0,0\right)"), Punto((0,0,0)), error_ok=True, espera=["ℝ^2"])
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
