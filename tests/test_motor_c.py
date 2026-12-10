import os, sys, time, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import ascii_a_sympy as P, latex_a_sympy as LS

x,y,z,n = (sp.Symbol(c, real=True) for c in "xyzn")
class _TO(Exception): pass
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(_TO()))
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
malos = 0
def txt(r):
    t = " ".join(str(b[1]) if b[0]!="tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"])
    return t.replace("**","").replace("\\left","").replace("\\right","")
def caso(titulo, fn, *a, espera=(), datos=None, ver=False, error_ok=False, **k):
    global malos
    t0=time.time(); _alarma(60)
    try: r = fn(*a, **k)
    except _TO: print(f"✗ {titulo}  ⏱ TIMEOUT"); malos+=1; return None
    finally: _alarma(0)
    dt=time.time()-t0; T=txt(r)
    faltan=[e for e in espera if e.lower() not in T.lower()]
    dato_ok=True
    for k_,v in (datos or {}).items():
        g=r["datos"].get(k_)
        if g is not None and g == v: c = True
        elif isinstance(v,sp.Basic) and g is not None and isinstance(g,sp.Basic):
            try: c = (sp.simplify(g-v)==0) or abs(float(sp.N(g-v)))<1e-9
            except Exception: c = (g==v)
        else: c = (g==v)
        if not c: print(f"     dato {k_} = {g!r}   esperado {v!r}"); dato_ok=False
    ok = not faltan and dato_ok and (error_ok or not any(b[0]=="error" for b in r["bloques"]))
    print(("✓ " if ok else "✗ ")+f"{titulo}  ({dt:.2f}s)"+("" if not faltan else f"  FALTA {faltan}"))
    if not ok: malos+=1
    if ver or not ok:
        for b in r["bloques"]:
            if b[0]=="tabla": print("      [tabla]", b[1], *[f"\n         {f}" for f in b[2][:5]])
            else: print(f"      {b[0]:6}", str(b[1])[:150])
    return r
I=sp.Integer; oo=sp.oo
print("── INTEGRALES INDEFINIDAS")
caso("∫x²", M.integral_indefinida, P("x^2"), x, datos={"primitiva": x**3/3}, espera=["Verificación"])
caso("∫1/x", M.integral_indefinida, P("1/x"), x, espera=["log"])
caso("∫e^(-x²) (función error)", M.integral_indefinida, P("exp(-x^2)"), x, espera=["función especial"])
caso("∫sin x cos x", M.integral_indefinida, P("sin(x)*cos(x)"), x, espera=["Verificación"])
print("── INTEGRALES DEFINIDAS / IMPROPIAS")
caso("∫0^1 x² = 1/3", M.integral_definida, P("x^2"), x, I(0), I(1), datos={"valor": sp.Rational(1,3), "converge": True})
caso("∫0^π sin = 2", M.integral_definida, P("sin(x)"), x, I(0), sp.pi, datos={"valor": I(2)}, espera=["Verificación numérica"])
caso("∫0^∞ e^-x = 1", M.integral_definida, P("exp(-x)"), x, I(0), oo, datos={"valor": I(1)}, espera=["impropia"])
caso("∫1^∞ 1/x diverge", M.integral_definida, P("1/x"), x, I(1), oo, datos={"converge": False}, espera=["diverge"])
caso("∫1^∞ 1/x² = 1", M.integral_definida, P("1/x^2"), x, I(1), oo, datos={"valor": I(1)})
caso("∫0^1 1/√x = 2 (impropia en 0)", M.integral_definida, P("1/sqrt(x)"), x, I(0), I(1), datos={"valor": I(2)}, espera=["impropia"])
caso("∫0^1 1/x diverge", M.integral_definida, P("1/x"), x, I(0), I(1), datos={"converge": False})
caso("∫-1^1 1/x² DIVERGE (sing. interior)", M.integral_definida, P("1/x^2"), x, I(-1), I(1), datos={"converge": False}, espera=["dentro del intervalo"])
caso("∫-1^1 1/x NO vale 0", M.integral_definida, P("1/x"), x, I(-1), I(1), datos={"converge": False})
caso("∫0^1 ln x = -1", M.integral_definida, P("ln(x)"), x, I(0), I(1), datos={"valor": I(-1)})
caso("∫-∞^∞ e^-x² = √π", M.integral_definida, P("exp(-x^2)"), x, -oo, oo, datos={"valor": sp.sqrt(sp.pi)})
caso("∫0^2π sin x = 0 (área con signo)", M.integral_definida, P("sin(x)"), x, I(0), 2*sp.pi, datos={"valor": I(0)})
caso("∫2^2 = 0", M.integral_definida, P("x"), x, I(2), I(2), datos={"valor": I(0)})
caso("∫0^1 sin(x²)... (no elemental: valor exacto o numérico)", M.integral_definida, P("sin(x^2)"), x, I(0), I(1))
print("── INTEGRALES MÚLTIPLES")
caso("∫0^1∫0^x y dy dx = 1/6", M.integral_multiple, P("y"), [(y, I(0), x), (x, I(0), I(1))], datos={"valor": sp.Rational(1,6)})
caso("área del cuadrado unitario = 1", M.integral_multiple, I(1), [(y, I(0), I(1)), (x, I(0), I(1))], datos={"valor": I(1)}, espera=["área"])
caso("∭ 1 sobre cubo [0,1]³ = 1", M.integral_multiple, I(1), [(z, I(0), I(1)), (y, I(0), I(1)), (x, I(0), I(1))], datos={"valor": I(1)}, espera=["volumen"])
caso("∫0^1∫0^1 xy = 1/4", M.integral_multiple, P("x*y"), [(y, I(0), I(1)), (x, I(0), I(1))], datos={"valor": sp.Rational(1,4)})
caso("límite interior depende de la variable interior (error)", M.integral_multiple, P("x*y"), [(y, I(0), I(1)), (x, I(0), y)], error_ok=True, espera=["INTERIOR"])
print("── SUCESIONES")
caso("n/(n+1) → 1 creciente", M.sucesion, P("n/(n+1)"), n, datos={"limite": I(1)}, espera=["converge", "creciente"])
caso("(-1)^n/n → 0 no monótona", M.sucesion, P("(-1)^n/n"), n, datos={"limite": I(0)}, espera=["no monótona"])
caso("2^n diverge", M.sucesion, P("2^n"), n, espera=["diverge", "geométrica"])
caso("(1+1/n)^n → e", M.sucesion, P("(1+1/n)^n"), n, datos={"limite": sp.E})
caso("3n+2 aritmética", M.sucesion, P("3*n+2"), n, espera=["aritmética"])
caso("(-1)^n oscila", M.sucesion, P("(-1)^n"), n, espera=["oscila"])
caso("1/(n-1) n0=1 (error)", M.sucesion, P("1/(n-1)"), n, 1, error_ok=True, espera=["no está definido"])
print("── SERIES")
caso("Σ1/n² converge, π²/6", M.serie, P("1/n^2"), n, 1, datos={"converge": True, "suma": sp.pi**2/6}, espera=["Serie $p$"])
caso("Σ1/n diverge (armónica)", M.serie, P("1/n"), n, 1, datos={"converge": False}, espera=["p=1"])
caso("Σ(1/2)^n geométrica, suma=2 (n≥0)", M.serie, P("(1/2)^n"), n, 0, datos={"converge": True, "suma": I(2)}, espera=["geométrica"])
caso("Σ(-1)^n/n condicional", M.serie, P("(-1)^n/n"), n, 1, datos={"converge": True, "tipo": "condicional"}, espera=["Leibniz", "CONDICIONALMENTE"])
caso("Σ(-1)^n/n² absoluta", M.serie, P("(-1)^n/n^2"), n, 1, datos={"converge": True, "tipo": "absoluta"})
caso("Σ n!/n^n razón → converge", M.serie, P("factorial(n)/n^n"), n, 1, datos={"converge": True}, espera=["razón"])
caso("Σ 1/(n²+1) comparación", M.serie, P("1/(n^2+1)"), n, 1, datos={"converge": True}, espera=["Comparación"])
caso("Σ n/(n+1) diverge (término)", M.serie, P("n/(n+1)"), n, 1, datos={"converge": False}, espera=["término"])
caso("Σ 1/(n ln n) diverge (integral)", M.serie, P("1/(n*ln(n))"), n, 2, datos={"converge": False}, espera=["integral"])
caso("Σ 1/(n(n+1)) = 1", M.serie, P("1/(n*(n+1))"), n, 1, datos={"converge": True, "suma": I(1)})
caso("Σ 2^n/n! = e²-1 (n≥1)", M.serie, P("2^n/factorial(n)"), n, 1, datos={"converge": True})
caso("Σ (-1)^n (hay oscilación) diverge", M.serie, P("(-1)^n"), n, 0, datos={"converge": False})
caso("Σ 1/√n diverge", M.serie, P("1/sqrt(n)"), n, 1, datos={"converge": False}, espera=["p="])
caso("primer término no definido (error)", M.serie, P("1/(n-1)"), n, 1, error_ok=True, espera=["no está definido"])
print("── SERIES DE POTENCIAS")
caso("Σ x^n/n! → R=∞", M.serie_potencias, P("x^n/factorial(n)"), n, x, 0, 0, datos={"radio": oo})
caso("Σ x^n → R=1, (-1,1)", M.serie_potencias, P("x^n"), n, x, 0, 0, datos={"radio": I(1), "intervalo": sp.Interval.open(-1,1)})
caso("Σ x^n/n → [-1,1)", M.serie_potencias, P("x^n/n"), n, x, 0, 1, datos={"radio": I(1), "intervalo": sp.Interval.Ropen(-1,1)})
caso("Σ x^n/n² → [-1,1]", M.serie_potencias, P("x^n/n^2"), n, x, 0, 1, datos={"radio": I(1), "intervalo": sp.Interval(-1,1)})
caso("Σ n! x^n → R=0", M.serie_potencias, P("factorial(n)*x^n"), n, x, 0, 0, datos={"radio": I(0)})
caso("Σ (x-2)^n/3^n → R=3, (-1,5)", M.serie_potencias, P("(x-2)^n/3^n"), n, x, 2, 0, datos={"radio": I(3), "intervalo": sp.Interval.open(-1,5)})
caso("sin x en x (sin n: error)", M.serie_potencias, P("x"), n, x, error_ok=True) if False else None
print("── NIVELES")
caso("x²+y²=1 circunferencia", M.niveles, P("x^2+y^2"), [x,y], [I(1), I(4)], espera=["circunferencia", "radio $1$", "radio $2$"])
caso("x²+4y²=4 elipse", M.niveles, P("x^2+4*y^2"), [x,y], [I(4)], espera=["elipse"])
caso("x²-y²=1 hipérbola; =0 dos rectas", M.niveles, P("x^2-y^2"), [x,y], [I(1), I(0)], espera=["hipérbola", "dos rectas"])
caso("y-x²=0 parábola", M.niveles, P("y-x^2"), [x,y], [I(0)], espera=["parábola"])
caso("x²+y²=-1 vacío", M.niveles, P("x^2+y^2"), [x,y], [I(-1)], espera=["vacío"])
caso("x²+y²+z²=4 esfera radio 2", M.niveles, P("x^2+y^2+z^2"), [x,y,z], [I(4)], espera=["esfera", "radio $2$"])
caso("1D: x²=4", M.niveles, P("x^2"), [x], [I(4)], espera=["x=-2", "x=2"])
print("── RELACIONES")
caso("x²<4", M.resolver_relacion, LS(r"x^{2}<4"), espera=["\\in", "-2, 2"])
caso("x²-5x+6=0", M.resolver_relacion, LS(r"x^{2}-5x+6=0"), espera=["2", "3", "2 solución"])
caso("0<x<1", M.resolver_relacion, LS(r"0<x<1"), espera=["(0, 1)"])
caso("x²<-1 sin solución", M.resolver_relacion, LS(r"x^{2}<-1"), espera=["No tiene solución"])
caso("x²+y²=1 circunferencia", M.resolver_relacion, LS(r"x^{2}+y^{2}=1"), espera=["circunferencia"])
caso("x²+y²≤1 región", M.resolver_relacion, LS(r"x^{2}+y^{2}\le 1"), espera=["región", "frontera es"])
print("── EVALUAR OPERACIONES ESCRITAS")
for lat, esp, dat in [
  (r"\lim_{x\to 0}\frac{\sin\left(x\right)}{x}", ["vale $1$"], None),
  (r"\lim_{(x,y)\to(0,0)}\frac{xy}{x^{2}+y^{2}}", ["NO existe"], None),
  (r"\int_{0}^{1}x^{2}\,dx", ["converge"], {"valor": sp.Rational(1,3)}),
  (r"\int x\,dx", ["x^{2}"], None),
  (r"\int_{0}^{1}\int_{0}^{x}y\,dy\,dx", ["Resultado"], {"valor": sp.Rational(1,6)}),
  (r"\sum_{k=1}^{n}k", ["n"], None),
  (r"\sum_{k=1}^{10}k^{2}", ["385"], {"valor": I(385)}),
  (r"\sum_{k=1}^{\infty}\frac{1}{k^{2}}", ["CONVERGE"], {"converge": True}),
  (r"\prod_{k=1}^{5}k", ["120"], {"valor": I(120)}),
  (r"\frac{d}{dx}x^{3}", ["3 x^{2}"], None),
  (r"\frac{\partial^{2}}{\partial x\partial y}x^{2}y", ["2 x"], None),
  (r"\nabla\left(x^{2}+y^{2}\right)", ["Gradiente"], None),
  (r"1+\lim_{x\to 0}\cos\left(x\right)", ["2"], {"valor": I(2)}),
]:
    caso(lat[:56], M.evaluar_operacion, LS(lat), espera=esp, datos=dat)
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} caso(s) con problemas")
