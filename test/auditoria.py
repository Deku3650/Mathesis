import os, sys, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import latex_a_sympy as LS, clasificar_entrada as C, ErrorLatex, ErrorNoSoportado
class _TO(Exception): pass
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(_TO()))
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
CAT = {
"C1 límites": [r"\lim_{x\to0}\frac{\sin x}{x}", r"\lim_{x\to\infty}\left(1+\frac{1}{x}\right)^{x}", r"\lim_{x\to0^{+}}x\ln x", r"\lim_{x\to2}\frac{x^{2}-4}{x-2}", r"\lim_{x\to1^{-}}\frac{1}{x-1}", r"\lim_{x\to\infty}\frac{3x^{2}+1}{2x^{2}-5}", r"\lim_{x\to0}\frac{e^{x}-1-x}{x^{2}}"],
"C1 derivadas": [r"\frac{d}{dx}\left(x^{2}\sin x\right)", r"\frac{d}{dx}\ln\left(\cos x\right)", r"\frac{d^{2}}{dx^{2}}e^{x^{2}}", r"\left(x^{3}\right)^{\prime}", r"\frac{d}{dx}\left(x^{x}\right)", r"\frac{d}{dx}\arctan\left(x^{2}\right)"],
"C1 integrales": [r"\int xe^{x}dx", r"\int_{0}^{1}x^{2}dx", r"\int\frac{1}{x^{2}+1}dx", r"\int_{0}^{\infty}e^{-x}dx", r"\int\sin^{2}x\,dx", r"\int_{-1}^{1}\frac{1}{x^{2}}dx", r"\int\frac{x}{\sqrt{1-x^{2}}}dx", r"\int_{0}^{\pi}\sin x\,dx"],
"C2 series/sucesiones": [r"\sum_{n=1}^{\infty}\frac{1}{n^{2}}", r"\sum_{n=0}^{\infty}\frac{x^{n}}{n!}", r"\sum_{n=1}^{\infty}\frac{\left(-1\right)^{n}}{n}", r"\sum_{n=1}^{\infty}\frac{n!}{n^{n}}", r"\lim_{n\to\infty}\left(1+\frac{1}{n}\right)^{n}", r"\sum_{n=1}^{\infty}\frac{1}{n}"],
"C2 sumas/prod finitas": [r"\sum_{i=1}^{n}\left(x_{i}-x_{i-1}\right)", r"\sum_{i=1}^{n}i^{3}", r"\prod_{i=1}^{n}\frac{i}{i+1}", r"\sum_{k=0}^{n}\binom{n}{k}"],
"C3 multivariable": [r"\frac{\partial}{\partial x}\left(x^{2}y\right)", r"\frac{\partial^{2}}{\partial x\partial y}\left(x^{2}y^{3}\right)", r"\nabla\left(x^{2}+y^{2}\right)", r"\lim_{\left(x,y\right)\to\left(0,0\right)}\frac{xy}{x^{2}+y^{2}}", r"\int_{0}^{1}\int_{0}^{x}xy\,dy\,dx", r"\int_{0}^{1}\int_{0}^{1}\int_{0}^{1}xyz\,dz\,dy\,dx", r"\nabla\left(xyz\right)"],
"C3 curvas": [r"\langle\cos t,\sin t,t\rangle,\ 0\le t\le 4\pi", r"r\left(t\right)=\langle t,t^{2}\rangle"],
"C3/C4 cálculo vectorial": [r"\nabla\cdot\langle x,y,z\rangle", r"\nabla\times\langle y,-x,0\rangle", r"\nabla\cdot\langle x^{2}y,yz,xz\rangle", r"\nabla\times\langle yz,xz,xy\rangle", r"\nabla^{2}\left(x^{2}+y^{2}+z^{2}\right)",
                           r"\iint_{\{(x,y)\mid x^{2}+y^{2}\le1\}}\left(x^{2}+y^{2}\right)dA", r"\iiint_{B_{1}\left(0,0,0\right)}z\,dV", r"\langle \sin\varphi\cos\theta,\sin\varphi\sin\theta,\cos\varphi\rangle,\ 0\le\varphi\le\pi,\ 0\le\theta\le2\pi"],
"C4 especiales": [r"\int_{0}^{2\pi}\int_{0}^{1}r^{2}\,dr\,d\theta", r"\langle u+v,u-v,uv\rangle", r"\int_{-\pi}^{\pi}x\sin\left(nx\right)dx", r"\frac{\partial^{2}u}{\partial x^{2}}", r"\Gamma\left(\frac{1}{2}\right)", r"\int_{0}^{\infty}e^{-x^{2}}dx"],
}
ok_t = 0; tot = 0; fallos = {}
for cat, lst in CAT.items():
    print(f"\n══ {cat}")
    for lat in lst:
        tot += 1
        _alarma(45)
        try:
            o = LS(lat); c = C(o); tipo = c["tipo"]
            if tipo in ("limite","integral","serie","suma","producto","derivada","gradiente","operacion") or isinstance(o, (sp.Limit, sp.Integral, sp.Sum, sp.Product, sp.Derivative)) or tipo in ("limite_multi","integral_multiple"):
                r = M.OPERACIONES["evaluar_operacion"](o)
            elif tipo == "curva": r = M.OPERACIONES["analizar_curva"](o, None)
            elif tipo == "campo": r = M.OPERACIONES["analizar_campo"](o)
            elif tipo == "operador_vec": r = M.OPERACIONES["evaluar_operador_vec"](o)
            elif tipo == "integral_region": r = M.OPERACIONES["integral_region"](o)
            elif tipo == "superficie": r = M.OPERACIONES["analizar_superficie"](o, None)
            elif tipo == "funcion": r = M.OPERACIONES["dominio"](o.expr if hasattr(o, "expr") else o, *c["variables"][:1]) if c["n"] == 1 else None
            else: r = M.OPERACIONES["evaluar_estructura"](o) if tipo in ("punto","vector","lista","conjunto","logica","vectorial","indexada","campo","operador_vec","integral_region","superficie","cuantificada","argumento","comparacion") else None
            errs = [b[1] for b in (r["bloques"] if r else []) if b[0] == "error"]
            if errs: print(f"  ✗ {lat[:58]:60}[{tipo}] → {errs[0][:90]}"); fallos.setdefault(cat, []).append(lat)
            else: ok_t += 1; print(f"  ✓ {lat[:58]:60}[{tipo}]")
        except (ErrorLatex, ErrorNoSoportado) as e: print(f"  ✗ {lat[:58]:60}PARSER → {str(e)[:90]}"); fallos.setdefault(cat, []).append(lat)
        except _TO: print(f"  ✗ {lat[:58]:60}TIMEOUT"); fallos.setdefault(cat, []).append(lat)
        except Exception as e: print(f"  ✗ {lat[:58]:60}EXC {type(e).__name__}: {str(e)[:70]}"); fallos.setdefault(cat, []).append(lat)
        finally: _alarma(0)
print(f"\nCOBERTURA: {ok_t}/{tot}")
