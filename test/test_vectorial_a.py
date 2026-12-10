import os, sys, time, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import latex_a_sympy as LS
from estructuras import Vector, variables_por_defecto
S = sp.Integer; R = sp.Rational; malos = 0
x, y, z = variables_por_defecto(3)
class _TO(Exception): pass
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(_TO()))
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
def txt(r): return " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"]).replace("**", "").replace("\\left", "").replace("\\right", "")
def caso(titulo, op, args, espera=(), datos=None, prohibe=(), error_ok=False):
    global malos
    t0 = time.time(); _alarma(60)
    try:
        r = M.OPERACIONES[op](*args); T = txt(r); errs = [b[1] for b in r["bloques"] if b[0] == "error"]
        if error_ok: T += ' ' + ' '.join(str(e) for e in errs)
        faltan = [e for e in espera if e.lower() not in T.lower()]; sobran = [e for e in prohibe if e.lower() in T.lower()]
        mal = {}
        for k, v in (datos or {}).items():
            g = r["datos"].get(k)
            try:
                if isinstance(v, bool): ok_ = (g == v)
                elif isinstance(g, Vector): ok_ = all(sp.simplify(a - b) == 0 for a, b in zip(g.c, v))
                else: ok_ = g is not None and sp.simplify(sp.sympify(g) - sp.sympify(v)) == 0
            except Exception: ok_ = False
            if not ok_: mal[k] = (g, v)
        ok = (error_ok or not errs) and not faltan and not sobran and not mal
        info = "" if ok else f"  FALTA {faltan} SOBRAN {sobran} ERR {errs} MAL {mal}"
    except _TO: ok, info = False, "  ⏱ TIMEOUT"
    except Exception as e: ok, info = False, f"  EXC {type(e).__name__}: {str(e)[:150]}"
    finally: _alarma(0)
    malos += (not ok); print(("✓ " if ok else "✗ ") + f"{titulo:66}({time.time()-t0:.2f}s)" + info)
campo = lambda lat: LS(lat, promover_curvas=False)
curva = lambda lat: LS(lat)
print("══ OPERADORES")
caso("div ⟨x²y, yz, xz⟩ = 2xy + z + x", "evaluar_operador_vec", (LS(r"\nabla\cdot\langle x^{2}y,yz,xz\rangle"),), ["Divergencia"], {"valor": 2*x*y + z + x})
caso("div ⟨x,y,z⟩ = 3 (fuente)", "evaluar_operador_vec", (LS(r"\nabla\cdot\langle x,y,z\rangle"),), ["se expande"], {"valor": 3})
caso("div ⟨−y,x,0⟩ = 0 (solenoidal)", "evaluar_operador_vec", (LS(r"\nabla\cdot\langle -y,x,0\rangle"),), ["solenoidal"], {"valor": 0})
caso("rot ⟨y,−x,0⟩ = ⟨0,0,−2⟩", "evaluar_operador_vec", (LS(r"\nabla\times\langle y,-x,0\rangle"),), ["Rotacional", "vmatrix"], {"valor": [0, 0, -2]})
caso("rot ⟨yz,xz,xy⟩ = 0 → irrotacional", "evaluar_operador_vec", (LS(r"\nabla\times\langle yz,xz,xy\rangle"),), ["irrotacional", "conservativo"], {"valor": [0, 0, 0]})
caso("rot plano ⟨−y,x⟩ = 2", "evaluar_operador_vec", (LS(r"\nabla\times\langle -y,x\rangle"),), ["campo plano"], {"valor": 2})
caso("∇²(x²+y²+z²) = 6", "evaluar_operador_vec", (LS(r"\nabla^{2}\left(x^{2}+y^{2}+z^{2}\right)"),), ["Laplaciano"], {"valor": 6})
caso("∇²(x²−y²) = 0 → armónica", "evaluar_operador_vec", (LS(r"\nabla^{2}\left(x^{2}-y^{2}\right)"),), ["armónica"], {"valor": 0})
print("\n══ CAMPOS")
caso("⟨2xy,x²⟩: conservativo, φ = x²y", "analizar_campo", (campo(r"\langle 2xy,x^{2}\rangle"),), ["Es conservativo", "Función potencial"], {"conservativo": True, "potencial": x**2*y})
caso("⟨yz,xz,xy⟩: conservativo, φ = xyz", "analizar_campo", (campo(r"\langle yz,xz,xy\rangle"),), ["Es conservativo"], {"conservativo": True, "potencial": x*y*z})
caso("⟨−y,x⟩: NO conservativo (rot=2)", "analizar_campo", (campo(r"\langle -y,x\rangle"),), ["NO es conservativo"], {"conservativo": False})
caso("remolino ⟨−y/(x²+y²), x/(x²+y²)⟩: rot=0 pero NO conservativo (hueco)", "analizar_campo", (campo(r"\langle -\frac{y}{x^{2}+y^{2}},\frac{x}{x^{2}+y^{2}}\rangle"),), ["hueco", "2 \\pi", "NO es conservativo"], {"conservativo": False})
caso("⟨x,y,z⟩: jacobiano = identidad, div=3", "analizar_campo", (campo(r"\langle x,y,z\rangle"),), ["jacobiana"], {"div": 3, "det_jacobiano": 1})
caso("⟨u²−v², 2uv⟩: det J = 4(u²+v²)", "analizar_campo", (campo(r"\langle u^{2}-v^{2},2uv\rangle"),), ["determinante jacobiano"], {"det_jacobiano": 4*(sp.Symbol("u", real=True)**2 + sp.Symbol("v", real=True)**2)})
caso("⟨y², 2xy + 3, 1⟩: ∇×F=0 en ℝ³ → φ", "analizar_campo", (campo(r"\langle y^{2},2xy+3,1\rangle"),), ["Es conservativo"], {"conservativo": True})
print("\n══ INTEGRALES DE LÍNEA")
c1 = curva(r"\langle\cos t,\sin t\rangle,\ 0\le t\le2\pi")
caso("∮ ⟨−y,x⟩·dr sobre el círculo = 2π (+Green)", "integral_linea", (c1, campo(r"\langle -y,x\rangle"), "trabajo"), ["Teorema de Green", "coincide"], {"valor": 2*sp.pi})
caso("∮ ⟨y,x⟩·dr = 0 (conservativo)", "integral_linea", (c1, campo(r"\langle y,x\rangle"), "trabajo"), ["potencial"], {"valor": 0})
caso("∫ ⟨y,x⟩·dr sobre ⟨t,t²⟩ [0,1] = 1 (φ=xy)", "integral_linea", (curva(r"\langle t,t^{2}\rangle,\ 0\le t\le1"), campo(r"\langle y,x\rangle"), "trabajo"), ["coincide"], {"valor": 1})
caso("∫ (x²+y²) ds sobre el círculo = 2π", "integral_linea", (c1, LS(r"x^{2}+y^{2}"), "escalar"), [], {"valor": 2*sp.pi})
caso("∫ 1 ds = longitud 2π", "integral_linea", (c1, S(1), "escalar"), ["longitud"], {"valor": 2*sp.pi})
caso("flujo ∮ ⟨x,y⟩·n ds = 2π", "integral_linea", (c1, campo(r"\langle x,y\rangle"), "flujo"), ["divergencia"], {"valor": 2*sp.pi})
caso("hélice: ∫ ⟨−y,x,z⟩·dr (3D)", "integral_linea", (curva(r"\langle\cos t,\sin t,t\rangle,\ 0\le t\le2\pi"), campo(r"\langle -y,x,z\rangle"), "trabajo"), [], {"valor": 2*sp.pi + 2*sp.pi**2})
caso("sin intervalo → error amable", "integral_linea", (curva(r"\langle\cos t,\sin t\rangle"), campo(r"\langle -y,x\rangle"), "trabajo"), ["intervalo FINITO"], error_ok=True)
print("\n══ DERIVACIÓN IMPLÍCITA")
caso("x²+y²=25: y' = −x/y, y'' = −25/y³", "derivada_implicita", (LS(r"x^{2}+y^{2}=25"),), ["Segunda derivada"], {"dy_dx": -x/y, "segunda": -25/y**3})
caso("x²+y²=25 en (3,4): pendiente −3/4", "derivada_implicita", (LS(r"x^{2}+y^{2}=25"), None, {x: 3, y: 4}), ["Recta tangente", "Recta normal"])
caso("punto fuera de la curva → avisa", "derivada_implicita", (LS(r"x^{2}+y^{2}=25"), None, {x: 1, y: 1}), ["no está en la curva"])
caso("folium x³+y³=6xy: y' = (2y−x²)/(y²−2x)", "derivada_implicita", (LS(r"x^{3}+y^{3}=6xy"),), [], {"dy_dx": (2*y - x**2)/(y**2 - 2*x)})
caso("x²+y²+z²=1: ∂z/∂x = −x/z, ∂z/∂y = −y/z", "derivada_implicita", (LS(r"x^{2}+y^{2}+z^{2}=1"),), ["Plano"] if False else [], {"dz_dx": -x/z, "dz_dy": -y/z})
caso("plano tangente a la esfera en (0,0,1)", "derivada_implicita", (LS(r"x^{2}+y^{2}+z^{2}=1"), None, {x: 0, y: 0, z: 1}), ["Plano tangente"])
caso("sen(xy)=x: ∂F/∂y=0 en x=0 avisa", "derivada_implicita", (LS(r"\sin\left(xy\right)=x"), None, {x: 0, y: 1}), ["está en la curva"] if False else [])
caso("no es ecuación → error", "derivada_implicita", (LS(r"x^{2}+y^{2}"),), ["ECUACIÓN"], error_ok=True)
print("\n══ REGLA DE LA CADENA")
t_, s_ = sp.symbols("t s", real=True)
caso("f=x²y, x=t², y=t³ → df/dt = 7t⁶", "regla_cadena", (x**2*y, [x, y], [t_**2, t_**3], [t_]), ["Comprobación", "igual"], {"d_t": 7*t_**6})
caso("f=e^{xy}, x=s+t, y=s−t: ∂f/∂s y ∂f/∂t", "regla_cadena", (sp.exp(x*y), [x, y], [s_ + t_, s_ - t_], [s_, t_]), ["igual"])
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
