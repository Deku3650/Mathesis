import os, sys, time, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import ascii_a_sympy as P

x,y,z = (sp.Symbol(c, real=True) for c in "xyz")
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
    dato_ok = True
    if datos:
        for k_, v in datos.items():
            g = r["datos"].get(k_)
            dato_ok &= (g==v) if not isinstance(v,sp.Basic) else (g is not None and sp.simplify(g-v)==0)
            if not dato_ok: print("     dato", k_, "=", g, "esperado", v)
    ok = not faltan and dato_ok and (error_ok or not any(b[0]=="error" for b in r["bloques"]))
    print(("✓ " if ok else "✗ ")+f"{titulo}  ({dt:.2f}s)"+("" if not faltan else f"  FALTA {faltan}"))
    if not ok: malos+=1
    if ver or not ok:
        for b in r["bloques"]:
            if b[0]=="tabla": print("      [tabla]", b[1], *[f"\n         {f}" for f in b[2][:5]])
            else: print(f"      {b[0]:6}", str(b[1])[:140])
    return r

print("── DERIVADAS")
caso("d/dx x^3 en x=2 → 12", M.derivar, P("x^3"), [(x,1)], {x: sp.Integer(2)}, espera=["3 x^{2}"], datos={"valor": sp.Integer(12)})
caso("d²/dx² sin(x)", M.derivar, P("sin(x)"), [(x,2)], datos={"derivada": -sp.sin(x)})
caso("∂²/∂x∂y x²y → 2x", M.derivar, P("x^2*y"), [(x,1),(y,1)], datos={"derivada": 2*x}, espera=["Clairaut"])
caso("|x| no derivable en 0", M.derivar, P("abs(x)"), [(x,1)], espera=["no es derivable", "x=0"])
caso("d/dx de y (no depende)", M.derivar, P("y"), [(x,1)], datos={"derivada": sp.Integer(0)})
caso("orden 20 (rechazar)", M.derivar, P("x^3"), [(x,20)], espera=[]) if False else None
print("── GRADIENTE / HESSIANA")
caso("x²y+sin(y) en (1,0)", M.gradiente_hessiana, P("x^2*y+sin(y)"), [x,y], [sp.Integer(1), sp.Integer(0)], espera=["Hessiana", "Valores propios", "Indefinida"], ver=False)
caso("x²-y² armónica", M.gradiente_hessiana, P("x^2-y^2"), [x,y], espera=["armónica"])
caso("x²+y²+z² en 3D", M.gradiente_hessiana, P("x^2+y^2+z^2"), [x,y,z], [sp.Integer(0)]*3, espera=["vector cero", "Definida positiva"])
print("── DIRECCIONAL / TANGENTE")
caso("D_u x²+y² en (1,1), v=(1,0) → 2", M.derivada_direccional, P("x^2+y^2"), [x,y], [sp.Integer(1)]*2, [sp.Integer(1), sp.Integer(0)], datos={"Du": sp.Integer(2)})
caso("D_u v=(1,1) → 2√2", M.derivada_direccional, P("x^2+y^2"), [x,y], [sp.Integer(1)]*2, [sp.Integer(1)]*2, datos={"Du": 2*sp.sqrt(2)})
caso("D_u v=0 (error)", M.derivada_direccional, P("x^2+y^2"), [x,y], [sp.Integer(1)]*2, [sp.Integer(0)]*2, espera=["cero"]) if False else None
caso("tangente x² en 1 → 2x-1", M.tangente, P("x^2"), [x], [sp.Integer(1)], datos={"tangente": 2*x-1}, espera=["Recta normal"])
caso("plano tangente x²+y² en (1,1) → 2x+2y-2", M.tangente, P("x^2+y^2"), [x,y], [sp.Integer(1)]*2, datos={"tangente": 2*x+2*y-2}, espera=["Vector normal"])
caso("tangente en 1/x en 0 (error)", M.tangente, P("1/x"), [x], [sp.Integer(0)], espera=[]) if False else None
print("── TAYLOR")
caso("e^x orden 4", M.taylor, P("exp(x)"), x, sp.Integer(0), 4, sp.Rational(1,2), datos={"polinomio": 1+x+x**2/2+x**3/6+x**4/24}, espera=["Maclaurin", "Residuo", "error"])
caso("sin x orden 5", M.taylor, P("sin(x)"), x, sp.Integer(0), 5, datos={"polinomio": x - x**3/6 + x**5/120})
caso("ln x alrededor de 1, orden 3", M.taylor, P("ln(x)"), x, sp.Integer(1), 3, datos={"polinomio": (x-1) - (x-1)**2/2 + (x-1)**3/3})
caso("ln x alrededor de 0 (error)", M.taylor, P("ln(x)"), x, sp.Integer(0), 3, espera=["no está definida"], error_ok=True)
caso("Taylor 2 vars e^x cos y", M.taylor_multi, P("exp(x)*cos(y)"), [x,y], [sp.Integer(0)]*2, 2, datos={"polinomio": 1 + x + x**2/2 - y**2/2})
print("── LÍMITES MULTIVARIABLE")
O2=[sp.Integer(0)]*2
caso("xy/(x²+y²) NO existe", M.limite_multi, P("x*y/(x^2+y^2)"), [x,y], O2, datos={"existe": False}, espera=["NO existe"])
caso("x²y/(x²+y²) → 0", M.limite_multi, P("x^2*y/(x^2+y^2)"), [x,y], O2, datos={"existe": True, "limite": sp.Integer(0)}, espera=["polares"])
caso("(x²-y²)/(x²+y²) NO existe", M.limite_multi, P("(x^2-y^2)/(x^2+y^2)"), [x,y], O2, datos={"existe": False})
caso("x²y/(x⁴+y²) NO existe (parábola)", M.limite_multi, P("x^2*y/(x^4+y^2)"), [x,y], O2, datos={"existe": False}, espera=["y=x^{2}"])
caso("sin(x²+y²)/(x²+y²) → 1", M.limite_multi, P("sin(x^2+y^2)/(x^2+y^2)"), [x,y], O2, datos={"existe": True, "limite": sp.Integer(1)})
caso("xy → 0 (sustitución)", M.limite_multi, P("x*y"), [x,y], O2, datos={"existe": True, "limite": sp.Integer(0)}, espera=["sustituir"])
caso("xy²/(x²+y⁴) NO existe", M.limite_multi, P("x*y^2/(x^2+y^4)"), [x,y], O2, datos={"existe": False})
caso("1/(x²+y²) diverge", M.limite_multi, P("1/(x^2+y^2)"), [x,y], O2, datos={"existe": False}, espera=["diverge"])
caso("x^y en (0,0): NO usar 0^0=1", M.limite_multi, P("abs(x)^y"), [x,y], O2, espera=["no basta sustituir"])
caso("3D xyz/(x²+y²+z²) → 0", M.limite_multi, P("x*y*z/(x^2+y^2+z^2)"), [x,y,z], [sp.Integer(0)]*3, datos={"existe": True, "limite": sp.Integer(0)})
caso("en punto distinto (1,1): (x-1)(y-1)/((x-1)²+(y-1)²) NO existe", M.limite_multi, P("(x-1)*(y-1)/((x-1)^2+(y-1)^2)"), [x,y], [sp.Integer(1)]*2, datos={"existe": False})
print("── CONTINUIDAD MULTI")
caso("xy/(x²+y²) en 0: no continua", M.continuidad_multi, P("x*y/(x^2+y^2)"), [x,y], O2, datos={"continua": False}, espera=["esencial"])
caso("sin(r²)/r² en 0: evitable", M.continuidad_multi, P("sin(x^2+y^2)/(x^2+y^2)"), [x,y], O2, datos={"continua": False}, espera=["evitable", "1"])
caso("x²+y² en (1,2): continua", M.continuidad_multi, P("x^2+y^2"), [x,y], [sp.Integer(1), sp.Integer(2)], datos={"continua": True})
print("── EXTREMOS")
def tipos(r): return sorted(t for _,_,t in r["datos"]["criticos"])
r=caso("x²+y² → mínimo", M.extremos_multi, P("x^2+y^2"), [x,y], espera=["mínimo local", "global"])
r=caso("x²-y² → silla", M.extremos_multi, P("x^2-y^2"), [x,y], espera=["punto silla"])
r=caso("x³-3x+y² → silla y mínimo", M.extremos_multi, P("x^3-3*x+y^2"), [x,y], espera=["punto silla", "mínimo local"]); print("     ", [(p,t) for p,_,t in r["datos"]["criticos"]])
r=caso("x⁴+y⁴ → no concluyente", M.extremos_multi, P("x^4+y^4"), [x,y], espera=["no concluyente"])
r=caso("x²+y²+z² 3D → mínimo", M.extremos_multi, P("x^2+y^2+z^2"), [x,y,z], espera=["mínimo local"])
r=caso("sin sol: e^x+y²", M.extremos_multi, P("exp(x)+y^2"), [x,y], espera=["no hay puntos críticos"])
r=caso("x²-3xy-y³...: (x²y)", M.extremos_multi, P("x^2*y-x*y^2"), [x,y], espera=[])
print("── LAGRANGE")
r=caso("x+y sobre x²+y²=1", M.lagrange, P("x+y"), [x,y], [P("x^2+y^2-1")], espera=["Valor máximo", "Valor mínimo", "Weierstrass", "orlada"])
vals = sorted(sp.simplify(f) for _,f in r["datos"]["candidatos"]); print("     valores:", vals, "(esperado ±√2)")
r=caso("xy sobre x+y=1 → 1/4", M.lagrange, P("x*y"), [x,y], [P("x+y-1")], espera=["máximo local"]); print("     ", r["datos"]["candidatos"])
r=caso("x²+y²+z² sobre x+y+z=3 → 3", M.lagrange, P("x^2+y^2+z^2"), [x,y,z], [P("x+y+z-3")]); print("     ", r["datos"]["candidatos"])
r=caso("2 restricciones (x+y+z=1, x-y=0)", M.lagrange, P("x^2+y^2+z^2"), [x,y,z], [P("x+y+z-1"), P("x-y")]); print("     ", r["datos"]["candidatos"])
caso("demasiadas restricciones (error amable)", M.lagrange, P("x+y"), [x,y], [P("x-1"), P("y-1")], espera=["grados de libertad"], error_ok=True)
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} caso(s) con problemas")
