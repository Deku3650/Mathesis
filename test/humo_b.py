import os, sys, signal, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import latex_a_sympy as LS
class _TO(Exception): pass
_HAS_ALARM = hasattr(signal, "SIGALRM")
if _HAS_ALARM:
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(_TO()))
def _alarma(seg):
    if _HAS_ALARM: signal.alarm(seg)
casos = [
 (r"3\in[0,5]", ["VERDADERA"]), (r"7\in[0,5]", ["FALSA"]), (r"7\notin[0,5]", ["VERDADERA"]), (r"(1,1)\in B_{1}\left(0,0\right)", ["FALSA", "Distancia"]),
 (r"\sqrt{2}\in\mathbb{Q}", ["FALSA"]), (r"x\in[0,1]", ["condición"]),
 (r"[0,1]\subset[0,2]", ["VERDADERA", "exacta"]), (r"[0,2]\subset[0,1]", ["FALSA"]), (r"B_{1}\left(0,0\right)\subset B_{2}\left(0,0\right)", ["VERDADERA", "exacta"]),
 (r"B_{2}\left(0,0\right)\subset B_{1}\left(0,0\right)", ["FALSA"]), (r"B_{1}\left(0,0\right)\subset[0,1]\times[0,1]", ["FALSA", "contraejemplo"]),
 (r"[0,1]=[0,1]", ["VERDADERA"]), (r"\mathbb{N}\subset\mathbb{Z}", ["VERDADERA"]), (r"\mathbb{Z}\subset\mathbb{N}", ["FALSA"]),
 (r"p\lor\lnot p", ["TAUTOLOGÍA", "Tabla"]), (r"p\land\lnot p", ["CONTRADICCIÓN"]), (r"p\Rightarrow q", ["CONTINGENCIA", "Contrapositiva"]),
 (r"\left(p\Rightarrow q\right)\Leftrightarrow\left(\lnot q\Rightarrow\lnot p\right)", ["TAUTOLOGÍA", "equivalentes"]),
 (r"\lnot\left(p\land q\right)\Leftrightarrow\left(\lnot p\lor\lnot q\right)", ["TAUTOLOGÍA"]),
 (r"x^{2}>4\Rightarrow x>2", ["no se cumple"]), (r"x>2\Rightarrow x^{2}>4", ["sí se cumple"]), (r"x<0\lor x>1", ["contingencia"]),
 (r"x^{2}+y^{2}<1\Rightarrow x<1", ["tautología"]),
 (r"\forall x\in\mathbb{R}:x^{2}\ge 0", ["VERDADERO", "exacta"]), (r"\forall x\in\mathbb{R}:x^{2}>0", ["FALSO", "x=0"]), (r"\exists x:x^{2}=4", ["VERDADERO", "Testigo"]),
 (r"\nexists x\in\mathbb{R}:x^{2}<0", ["VERDADERO"]), (r"\forall x\exists y:y>x", ["VERDADERO"]), (r"\exists y\forall x:y>x", ["FALSO"]),
 (r"\forall x\in\mathbb{N}:x\ge 1", ["VERDADERO"]), (r"\forall x\in\left(0,1\right),x^{2}<x", ["VERDADERO"]), (r"\forall x,y\in\mathbb{R}:x^{2}+y^{2}\ge 0", ["VERDADERO"]),
 (r"\forall x\exists y:y^{2}=x", ["FALSO"]),
 (r"p\Rightarrow q,p\therefore q", ["VÁLIDO", "Modus ponens"]), (r"p\Rightarrow q,q\therefore p", ["INVÁLIDO", "Falacia"]), (r"p\Rightarrow q,\lnot q\therefore\lnot p", ["VÁLIDO", "Modus tollens"]),
 (r"p\lor q,\lnot p\therefore q", ["VÁLIDO", "disyuntivo"]), (r"p\Rightarrow q,q\Rightarrow r\therefore p\Rightarrow r", ["VÁLIDO", "hipotético"]),
 (r"x\equiv x", ["idénticas"]), (r"\left(x+1\right)^{2}\equiv x^{2}+2x+1", ["idénticas"]), (r"\left(x+1\right)^{2}\equiv x^{2}+1", ["NO son idénticas"]),
 (r"\pi\approx 3.14", ["aproximadamente iguales"]), (r"\pi\approx 3", ["NO aproximadamente"]), (r"17\equiv 2\pmod{5}", ["congruentes"]), (r"17\equiv 3\pmod{5}", ["NO son congruentes"]),
 (r"3x\equiv 6\pmod{9}", ["Solución", "mcd"]), (r"2x\equiv 1\pmod{4}", ["No tiene solución"]), (r"3\mid 12", ["Sí", "Divisores"]), (r"5\mid 12", ["No"]),
]
malos = 0
for lat, esp in casos:
    _alarma(40)
    try:
        r = M.OPERACIONES["evaluar_estructura"](LS(lat))
        T = " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"]).replace("**", "").replace("\\left", "").replace("\\right", "")
        errores = [b[1] for b in r["bloques"] if b[0] == "error"]
        faltan = [e for e in esp if e.lower() not in T.lower()]
        ok = not errores and not faltan
    except _TO: ok, faltan, errores = False, [], ["TIMEOUT"]
    finally: _alarma(0)
    malos += (not ok)
    print(("✓ " if ok else "✗ ") + lat[:64] + ("" if ok else f"   FALTA {faltan} ERR {str(errores)[:110]}"))
print(f"\n{len(casos)-malos}/{len(casos)} pasan")
