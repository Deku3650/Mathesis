import os, sys, time, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import latex_a_sympy as LS
S = sp.Integer; R = sp.Rational; malos = 0
class _TO(Exception): pass
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(_TO()))
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
def txt(r): return " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"]).replace("**", "")
def caso(titulo, lat, valor, espera=(), prohibe=(), tol=1e-9):
    global malos
    t0 = time.time(); _alarma(75)
    try:
        o = LS(lat); r = M.OPERACIONES["integral_region"](o)
        T = txt(r); errs = [b[1] for b in r["bloques"] if b[0] == "error"]
        v = r["datos"].get("valor")
        v_ok = v is not None and abs(float(sp.N(v)) - float(sp.N(valor))) < tol * max(1, abs(float(sp.N(valor))))
        faltan = [e for e in espera if e.lower() not in T.lower()]; sobran = [e for e in prohibe if e.lower() in T.lower()]
        mcmal = "NO coincide" in T
        ok = not errs and v_ok and not faltan and not sobran and not mcmal
        info = "" if ok else f"  valor={v!r} esperado={valor} FALTA {faltan} SOBRAN {sobran} ERR {errs} MC_mal={mcmal}"
    except _TO: ok, info = False, "  ⏱ TIMEOUT"
    except Exception as e: ok, info = False, f"  EXC {type(e).__name__}: {str(e)[:150]}"
    finally: _alarma(0)
    malos += (not ok); print(("✓ " if ok else "✗ ") + f"{titulo:64}({time.time()-t0:.2f}s)" + info)
print("══ DOBLES")
caso("rectángulo [0,1]×[0,2]: ∬ xy = 1", r"\iint_{[0,1]\times[0,2]}xy\,dx\,dy", 1)
caso("triángulo 0≤y≤x≤1: ∬ (x+y) = 1/2", r"\iint_{0\le x\le1,\,0\le y\le x}\left(x+y\right)dA", R(1, 2))
caso("disco unitario: ∬ (x²+y²) = π/2 (polares)", r"\iint_{\{(x,y)\mid x^{2}+y^{2}\le1\}}\left(x^{2}+y^{2}\right)dA", sp.pi/2, ["polares", "jacobiano"])
caso("entre y=x² y y=x: área = 1/6", r"\iint_{\{(x,y)\mid x^{2}\le y\le x\}}dA", R(1, 6), ["Área"])
caso("e^{y²} sobre 0≤x≤y≤1 (cambia el orden) = (e−1)/2", r"\iint_{0\le x\le y,\,0\le y\le1}e^{y^{2}}\,dy\,dx", (sp.E - 1)/2, ["otro método"])
caso("semidisco x²+y²≤4, y≥0: ∬ y = 16/3", r"\iint_{\{(x,y)\mid x^{2}+y^{2}\le4,\,y\ge0\}}y\,dA", R(16, 3))
caso("corona 1≤x²+y²≤4: área = 3π", r"\iint_{\{(x,y)\mid 1\le x^{2}+y^{2}\le4\}}dA", 3*sp.pi, ["polares"])
caso("triángulo x,y≥0, x+y≤1: ∬ xy = 1/24", r"\iint_{\{(x,y)\mid x\ge0,y\ge0,x+y\le1\}}xy\,dA", R(1, 24))
caso("sector x,y≥0, x²+y²≤1: área π/4", r"\iint_{\{(x,y)\mid x\ge0,y\ge0,x^{2}+y^{2}\le1\}}dA", sp.pi/4)
caso("bola B₁(0,0): ∬ (1 − x² − y²) = π/2", r"\iint_{B_{1}\left(0,0\right)}\left(1-x^{2}-y^{2}\right)dA", sp.pi/2)
caso("centroide del triángulo: aplicaciones", r"\iint_{\{(x,y)\mid x\ge0,y\ge0,x+y\le1\}}dA", R(1, 2), ["centroide", "frac{1}{3}"])
print("\n══ TRIPLES")
caso("cubo [0,1]³: ∭ xyz = 1/8", r"\iiint_{[0,1]\times[0,1]\times[0,1]}xyz\,dV", R(1, 8))
caso("tetraedro: volumen = 1/6", r"\iiint_{\{(x,y,z)\mid x\ge0,y\ge0,z\ge0,x+y+z\le1\}}dV", R(1, 6), ["Volumen"])
caso("bola unitaria: volumen = 4π/3", r"\iiint_{B_{1}\left(0,0,0\right)}dV", 4*sp.pi/3, ["esféricas"])
caso("hemisferio: ∭ z dV = π/4", r"\iiint_{\{(x,y,z)\mid x^{2}+y^{2}+z^{2}\le1,z\ge0\}}z\,dV", sp.pi/4)
caso("cilindro x²+y²≤1, 0≤z≤2: volumen 2π", r"\iiint_{\{(x,y,z)\mid x^{2}+y^{2}\le1,0\le z\le2\}}dV", 2*sp.pi, ["cilíndricas"])
caso("entre paraboloide y plano: x²+y²≤z≤4: 8π", r"\iiint_{\{(x,y,z)\mid x^{2}+y^{2}\le z,z\le4\}}dV", 8*sp.pi)
caso("bola de centro (1,0,0): volumen 4π/3", r"\iiint_{B_{1}\left(1,0,0\right)}dV", 4*sp.pi/3)
caso("∭ ∇·⟨x,y,z⟩ dV sobre bola radio 2 = 32π", r"\iiint_{B_{2}\left(0,0,0\right)}\nabla\cdot\langle x,y,z\rangle\,dV", 32*sp.pi)
caso("∭ (x²+y²+z²) sobre bola radio 1 = 4π/5", r"\iiint_{B_{1}\left(0,0,0\right)}\left(x^{2}+y^{2}+z^{2}\right)dV", 4*sp.pi/5)
caso("cono z ≥ √(x²+y²)·… : z² ≥ x²+y², 0≤z≤1: π/3", r"\iiint_{\{(x,y,z)\mid x^{2}+y^{2}\le z^{2},0\le z\le1\}}dV", sp.pi/3)
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
