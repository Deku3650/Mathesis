import os, sys, time, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import latex_a_sympy as LS
from estructuras import Vector, variables_por_defecto, Bola, Punto
S = sp.Integer; R = sp.Rational; malos = 0
x, y, z = variables_por_defecto(3)
class _TO(Exception): pass
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(_TO()))
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
def txt(r): return " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"]).replace("**", "").replace("\\left", "").replace("\\right", "")
def caso(titulo, op, args, espera=(), datos=None, error_ok=False):
    global malos
    t0 = time.time(); _alarma(80)
    try:
        r = M.OPERACIONES[op](*args); T = txt(r); errs = [b[1] for b in r["bloques"] if b[0] == "error"]
        if error_ok: T += " " + " ".join(str(e) for e in errs)
        faltan = [e for e in espera if e.lower() not in T.lower()]; mal = {}
        for k, v in (datos or {}).items():
            g = r["datos"].get(k)
            try: ok_ = (g == v) if isinstance(v, (bool, str)) else (g is not None and abs(float(sp.N(sp.sympify(g) - sp.sympify(v)))) < 1e-7)
            except Exception: ok_ = False
            if not ok_: mal[k] = (g, v)
        ok = (error_ok or not errs) and not faltan and not mal
        info = "" if ok else f"  FALTA {faltan} ERR {errs} MAL {mal}"
    except _TO: ok, info = False, "  ⏱ TIMEOUT"
    except Exception as e: ok, info = False, f"  EXC {type(e).__name__}: {str(e)[:170]}"
    finally: _alarma(0)
    malos += (not ok); print(("✓ " if ok else "✗ ") + f"{titulo:66}({time.time()-t0:.2f}s)" + info)
campo = lambda lat: LS(lat, promover_curvas=False)
esfera = LS(r"\langle 2\sin\varphi\cos\theta,2\sin\varphi\sin\theta,2\cos\varphi\rangle,\ 0\le\varphi\le\pi,\ 0\le\theta\le2\pi")
esf1 = LS(r"\langle \sin\varphi\cos\theta,\sin\varphi\sin\theta,\cos\varphi\rangle,\ 0\le\varphi\le\pi,\ 0\le\theta\le2\pi")
hemi = LS(r"\langle \sin\varphi\cos\theta,\sin\varphi\sin\theta,\cos\varphi\rangle,\ 0\le\varphi\le\frac{\pi}{2},\ 0\le\theta\le2\pi")
print("══ SUPERFICIES")
caso("esfera r=2: área 16π, K=1/4, es una esfera", "analizar_superficie", (esfera,), ["esfera", "radio", "singular"], {"area": 16*sp.pi, "K": R(1, 4)})
caso("cilindro ⟨cos u,sin u,v⟩: área 6π, K=0, cilíndrica", "analizar_superficie", (LS(r"\langle\cos u,\sin u,v\rangle,\ 0\le u\le2\pi,\ 0\le v\le3"),), ["cilíndrica", "regular"], {"area": 6*sp.pi, "K": 0})
caso("plano ⟨u,v,u+v⟩: área √3, K=H=0", "analizar_superficie", (LS(r"\langle u,v,u+v\rangle,\ 0\le u\le1,\ 0\le v\le1"),), ["plano"], {"area": sp.sqrt(3), "K": 0, "H": 0})
caso("paraboloide ⟨u cos v,u sin v,u²⟩: área π(5√5−1)/6", "analizar_superficie", (LS(r"\langle u\cos v,u\sin v,u^{2}\rangle,\ 0\le u\le1,\ 0\le v\le2\pi"),), ["Área"], {"area": sp.pi*(5*sp.sqrt(5) - 1)/6})
caso("cono ⟨u cos v,u sin v,u⟩: área √2π, K=0", "analizar_superficie", (LS(r"\langle u\cos v,u\sin v,u\rangle,\ 0\le u\le1,\ 0\le v\le2\pi"),), ["desarrollable", "singular"], {"area": sp.sqrt(2)*sp.pi, "K": 0})
caso("silla ⟨u,v,u²−v²⟩: K<0 en el origen (plano tangente)", "analizar_superficie", (LS(r"\langle u,v,u^{2}-v^{2}\rangle,\ -1\le u\le1,\ -1\le v\le1"), (0, 0)), ["Plano tangente", "z = 0"])
caso("plano tangente a la esfera en (π/2, 0): x = 1", "analizar_superficie", (esf1, (sp.pi/2, 0)), ["Plano tangente", "x = 1", "Recta normal"])
caso("sin dominio: pide el dominio para el área", "analizar_superficie", (LS(r"\langle u\cos v,u\sin v,u^{2}\rangle"),), ["dominio de los parámetros"])
print("\n══ INTEGRALES DE SUPERFICIE Y FLUJO")
caso("∬ z dS sobre el hemisferio unitario = π", "integral_superficie", (hemi, LS(r"z"), "escalar"), ["Resultado"], {"valor": sp.pi})
caso("flujo de ⟨x,y,z⟩ por la esfera unitaria = 4π", "integral_superficie", (esf1, campo(r"\langle x,y,z\rangle"), "flujo"), ["Flujo"], {"valor": 4*sp.pi})
caso("área de la esfera unitaria (modo área) = 4π", "integral_superficie", (esf1, None, "area"), [], {"valor": 4*sp.pi})
caso("∬ (x²+y²) dS sobre la esfera unitaria = 8π/3", "integral_superficie", (esf1, LS(r"x^{2}+y^{2}"), "escalar"), [], {"valor": 8*sp.pi/3})
caso("sin dominio → error amable", "integral_superficie", (LS(r"\langle u\cos v,u\sin v,u^{2}\rangle"), campo(r"\langle x,y,z\rangle"), "flujo"), ["DOMINIO"], error_ok=True)
print("\n══ TEOREMAS")
caso("Green: disco unitario, F=⟨−y,x⟩: ambos lados 2π", "teorema_green", (campo(r"\langle -y,x\rangle"), Bola(Punto((0, 0)), S(1))), ["coinciden"], {"doble": 2*sp.pi, "linea": 2*sp.pi, "coincide": True})
caso("Green: rectángulo [0,1]×[0,2], F=⟨xy,x²⟩: ambos lados 1", "teorema_green", (campo(r"\langle xy,x^{2}\rangle"), LS(r"[0,1]\times[0,2]")), ["coinciden"], {"doble": 1, "coincide": True})
caso("Green: disco centrado en (1,1), F=⟨y²,x⟩", "teorema_green", (campo(r"\langle y^{2},x\rangle"), Bola(Punto((1, 1)), S(2))), ["coinciden"], {"coincide": True})
caso("Gauss: bola r=2, F=⟨x,y,z⟩: 32π", "teorema_gauss", (campo(r"\langle x,y,z\rangle"), Bola(Punto((0, 0, 0)), S(2))), ["coinciden"], {"triple": 32*sp.pi, "flujo": 32*sp.pi, "coincide": True})
caso("Gauss: bola r=1, F=⟨x²,y²,z²⟩: 0 (simetría)", "teorema_gauss", (campo(r"\langle x^{2},y^{2},z^{2}\rangle"), Bola(Punto((0, 0, 0)), S(1))), ["coinciden"], {"coincide": True})
caso("Gauss: bola desplazada, F=⟨x²,0,0⟩", "teorema_gauss", (campo(r"\langle x^{2},0,0\rangle"), Bola(Punto((1, 0, 0)), S(1))), ["coinciden"], {"coincide": True})
caso("Stokes: hemisferio, F=⟨−y,x,0⟩: ambos lados 2π", "teorema_stokes", (campo(r"\langle -y,x,0\rangle"), hemi), ["coinciden"], {"superficie": 2*sp.pi, "borde": 2*sp.pi, "coincide": True})
caso("Stokes: paraboloide, F=⟨z,x,y⟩", "teorema_stokes", (campo(r"\langle z,x,y\rangle"), LS(r"\langle u\cos v,u\sin v,u^{2}\rangle,\ 0\le u\le1,\ 0\le v\le2\pi")), ["coinciden"], {"coincide": True})
caso("Stokes: dominio no rectangular → error amable", "teorema_stokes", (campo(r"\langle -y,x,0\rangle"), LS(r"\langle u,v,u+v\rangle,\ u^{2}+v^{2}\le1")), ["rectangular"], error_ok=True)
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
