import os, sys, time, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import ascii_a_sympy as P

x = sp.Symbol("x", real=True); y = sp.Symbol("y", real=True)

def mostrar(r, solo=None, largo=150):
    for bl in r["bloques"]:
        k = bl[0]
        if solo and k not in solo: continue
        if k == "tabla": print("    [tabla]", bl[1], *[f"\n       {f}" for f in bl[2][:6]])
        else: print(f"    {k:6}", str(bl[1])[:largo])

import signal
class _TO(Exception): pass
def _h(sig, frm): raise _TO()
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, _h)
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
def prueba(titulo, fn, *a, mostrar_todo=False, **k):
    t0 = time.time()
    _alarma(25)
    try: r = fn(*a, **k)
    except _TO:
        print(f"\n── {titulo}  ⏱ TIMEOUT >25s  <<<<<<<<<<<<<<<<<<<<<<<<"); return {"bloques": [], "datos": {}}
    finally: _alarma(0)
    dt = time.time()-t0
    print(f"\n── {titulo}  ({dt:.2f}s)")
    mostrar(r) if mostrar_todo else None
    return r

def contiene(r, *frases):
    txt = " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"])
    txt = txt.replace("**", "").replace("\\left", "").replace("\\right", "")
    faltan = [f for f in frases if f.lower() not in txt.lower()]
    print(("   ✓ " if not faltan else "   ✗ FALTA ") + ("contiene " + " | ".join(frases) if not faltan else str(faltan)))
    return not faltan

malos = 0
def ok(c):
    global malos
    malos += (not c)

print("="*70, "\nDOMINIO"); 
r = prueba("sqrt(x)/(x-1)", M.dominio, P("sqrt(x)/(x-1)")); ok(contiene(r, "no puede ser cero", "no negativo", "[0, 1)"))
r = prueba("ln(x)", M.dominio, P("ln(x)")); ok(contiene(r, "positivo", "(0, \\infty)")); print("   rango:", r["datos"].get("rango"))
r = prueba("1/(x^2-4)", M.dominio, P("1/(x^2-4)")); ok(contiene(r, "x^{2} - 4 \\neq 0"))
r = prueba("sqrt(-x^2-1)  (vacío)", M.dominio, P("sqrt(-x^2-1)")); ok(contiene(r, "NINGÚN"))
r = prueba("2 variables ln(x*y)/sqrt(x-y)", M.dominio, P("ln(x*y)/sqrt(x-y)"), mostrar_todo=True); ok(contiene(r, "TODAS"))

print("="*70, "\nCEROS Y CORTES")
r = prueba("x^2-4", M.ceros_cortes, P("x^2-4"), x); ok(contiene(r, "x=-2", "x=2", "f(0)=-4"))
r = prueba("sin(x) (periódica)", M.ceros_cortes, P("sin(x)"), x); ok(contiene(r, "ventana"))
r = prueba("x^2+1", M.ceros_cortes, P("x^2+1"), x); ok(contiene(r, "no tiene solución real"))
r = prueba("1/x (sin corte con y)", M.ceros_cortes, P("1/x"), x); ok(contiene(r, "no está definida en $x=0$"))

print("="*70, "\nSIMETRÍA / PERIODO")
for f, esp in [("x^2","PAR"),("x^3","IMPAR"),("x+1","Sin simetría"),("cos(x)","PAR")]:
    r = prueba(f, M.simetria_periodo, P(f), x); ok(contiene(r, esp))
r = prueba("sin(2x) periodo", M.simetria_periodo, P("sin(2*x)"), x); ok(contiene(r, "IMPAR", "T=\\pi"))

print("="*70, "\nASÍNTOTAS")
r = prueba("1/(x-1)", M.asintotas, P("1/(x-1)"), x, mostrar_todo=True); ok(contiene(r, "x=1", "y=0"))
r = prueba("(x^2+1)/x", M.asintotas, P("(x^2+1)/x"), x, mostrar_todo=True); ok(contiene(r, "x=0", "y=1\\,x"))
r = prueba("atan(x)", M.asintotas, P("atan(x)"), x); ok(contiene(r, "\\frac{\\pi}{2}"))
r = prueba("exp(x)", M.asintotas, P("exp(x)"), x); ok(contiene(r, "y=0", "Verticales: ninguna"))
r = prueba("(x^2-1)/(x-1)  [hueco, NO asíntota]", M.asintotas, P("(x^2-1)/(x-1)"), x); ok(contiene(r, "Verticales: ninguna"))
r = prueba("tan(x)", M.asintotas, P("tan(x)"), x); mostrar(r, solo={"md"}, largo=110)

print("="*70, "\nMONOTONÍA Y EXTREMOS")
r = prueba("x^3-3x", M.monotonia_extremos, P("x^3-3*x"), x, mostrar_todo=True)
ok(contiene(r, "máximo local", "mínimo local", "x=-1", "x=1"))
r = prueba("|x|  (pico)", M.monotonia_extremos, P("abs(x)"), x); ok(contiene(r, "mínimo local"))
r = prueba("x^4 (f''(0)=0)", M.monotonia_extremos, P("x^4"), x); ok(contiene(r, "mínimo local"))
r = prueba("x^3 (sin extremos)", M.monotonia_extremos, P("x^3"), x); ok(contiene(r, "ni máximo ni mínimo"))
r = prueba("sin(x)", M.monotonia_extremos, P("sin(x)"), x); ok(contiene(r, "ventana", "máximo local", "mínimo local"))

print("="*70, "\nCONCAVIDAD")
r = prueba("x^3", M.concavidad, P("x^3"), x, mostrar_todo=True); ok(contiene(r, "inflexión", "x"))
r = prueba("x^4-2x^2", M.concavidad, P("x^4-2*x^2"), x); ok(contiene(r, "cóncava hacia arriba", "cóncava hacia abajo"))
r = prueba("x^2 (sin inflexión)", M.concavidad, P("x^2"), x); ok(contiene(r, "ninguno"))

print("="*70, "\nCONTINUIDAD")
r = prueba("(x^2-1)/(x-1)", M.continuidad_1d, P("(x^2-1)/(x-1)"), x, mostrar_todo=True); ok(contiene(r, "evitable", "2"))
r = prueba("1/x", M.continuidad_1d, P("1/x"), x); ok(contiene(r, "infinita"))
r = prueba("sin(1/x)", M.continuidad_1d, P("sin(1/x)"), x); ok(contiene(r, "esencial"))
r = prueba("sqrt(x) (frontera)", M.continuidad_1d, P("sqrt(x)"), x); ok(contiene(r, "frontera"))
r = prueba("x^2+1 (todo R)", M.continuidad_1d, P("x^2+1"), x); ok(contiene(r, "continua en todo su dominio"))
from interprete_latex import latex_a_sympy as LS
pw = LS(r"\begin{cases}x^{2} & x<1\\ x+2 & x\ge 1\end{cases}")
r = prueba("por trozos con SALTO en 1", M.continuidad_1d, pw, x, mostrar_todo=True); ok(contiene(r, "salto"))
pw2 = LS(r"\begin{cases}x+1 & x<1\\ 2 & x\ge 1\end{cases}")
r = prueba("por trozos CONTINUA en 1", M.continuidad_1d, pw2, x); ok(contiene(r, "continua"))

print("="*70, "\nLÍMITES")
r = prueba("sin(x)/x en 0", M.limite_1d, P("sin(x)/x"), x, sp.Integer(0), "+-", mostrar_todo=True); ok(contiene(r, "vale $1$", "0}{0}", "Hôpital"))
r = prueba("1/x en 0", M.limite_1d, P("1/x"), x, sp.Integer(0), "+-"); ok(contiene(r, "NO existe", "asíntota vertical"))
r = prueba("1/x en 0+", M.limite_1d, P("1/x"), x, sp.Integer(0), "+"); ok(contiene(r, "\\infty"))
r = prueba("(1+1/x)^x en oo", M.limite_1d, P("(1+1/x)^x"), x, sp.oo, "+-", mostrar_todo=True); ok(contiene(r, "e", "indeterminada"))
r = prueba("|x|/x en 0", M.limite_1d, P("abs(x)/x"), x, sp.Integer(0), "+-"); ok(contiene(r, "NO existe", "salto"))
r = prueba("(x^2-1)/(x-1) en 1", M.limite_1d, P("(x^2-1)/(x-1)"), x, sp.Integer(1), "+-"); ok(contiene(r, "vale $2$"))
r = prueba("ln(x) en 0+", M.limite_1d, P("ln(x)"), x, sp.Integer(0), "+"); ok(contiene(r, "-\\infty"))
r = prueba("exp(-x) en oo", M.limite_1d, P("exp(-x)"), x, sp.oo, "+-"); ok(contiene(r, "vale $0$"))
r = prueba("x*sin(1/x) en 0", M.limite_1d, P("x*sin(1/x)"), x, sp.Integer(0), "+-"); ok(contiene(r, "vale $0$"))
r = prueba("sin(1/x) en 0", M.limite_1d, P("sin(1/x)"), x, sp.Integer(0), "+-"); ok(contiene(r, "no existe"))
r = prueba("(x^2+1)/(x^2-1) en oo (oo/oo)", M.limite_1d, P("(x^2+1)/(x^2-1)"), x, sp.oo, "+-"); ok(contiene(r, "vale $1$"))

print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} grupo(s) con fallos")
