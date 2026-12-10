import sympy as sp
from interprete_latex import (latex_a_sympy, ascii_a_sympy, ascii_lista, leer_en_espanol,
    clasificar_entrada, diagnosticar, ErrorLatex, ErrorNoSoportado, LimiteMulti, Gradiente)
x,y,z,t,n = (sp.Symbol(c, real=True) for c in "xyztn")
k = sp.Symbol("k", integer=True)

malos = 0
def chk(nombre, cond, extra=""):
    global malos
    if not cond: malos += 1
    print(("✓ " if cond else "✗ ")+nombre+("" if cond else f"   {extra}"))

print("===== 1. OPERACIONES: se interpretan como el objeto correcto =====")
casos = [
 (r"\lim_{x\to 0}\frac{\sin\left(x\right)}{x}",          sp.Limit(sp.sin(x)/x, x, 0, "+-")),
 (r"\lim_{x\to 0^{+}}\frac{1}{x}",                        sp.Limit(1/x, x, 0, "+")),
 (r"\lim_{x\to 0^{-}}\frac{1}{x}",                        sp.Limit(1/x, x, 0, "-")),
 (r"\lim_{x\to \infty}\frac{1}{x}",                       sp.Limit(1/x, x, sp.oo, "+-")),
 (r"\lim_{x\to -\infty}\exponentialE^{x}",                sp.Limit(sp.exp(x), x, -sp.oo, "+-")),
 (r"\lim_{(x,y)\to(0,0)}\frac{xy}{x^{2}+y^{2}}",          LimiteMulti(x*y/(x**2+y**2), sp.Tuple(x,y), sp.Tuple(0,0))),
 (r"\int x^{2}\,\mathrm{d}x",                             sp.Integral(x**2, x)),
 (r"\int_{0}^{1}x^{2}\,\mathrm{d}x",                      sp.Integral(x**2, (x,0,1))),
 (r"\int_{0}^{\infty}\exponentialE^{-x}\,\mathrm{d}x",    sp.Integral(sp.exp(-x), (x,0,sp.oo))),
 (r"\int_{0}^{1}\int_{0}^{x}y\,\mathrm{d}y\,\mathrm{d}x", sp.Integral(y, (y,0,x), (x,0,1))),
 (r"\int \mathrm{d}x",                                    sp.Integral(1, x)),
 (r"\int_{1}^{2}\frac{1}{x}dx",                           sp.Integral(1/x, (x,1,2))),
 (r"\sum_{k=1}^{n}k",                                     sp.Sum(k, (k,1,n))),
 (r"\sum_{k=1}^{\infty}\frac{1}{k^{2}}",                  sp.Sum(1/k**2, (k,1,sp.oo))),
 (r"\prod_{k=1}^{5}k",                                    sp.Product(k, (k,1,5))),
 (r"\frac{\mathrm{d}}{\mathrm{d}x}x^{2}",                 sp.Derivative(x**2, x)),
 (r"\frac{d}{dx}\sin\left(x\right)",                      sp.Derivative(sp.sin(x), x)),
 (r"\frac{\mathrm{d}^{2}}{\mathrm{d}x^{2}}x^{3}",         sp.Derivative(x**3, (x,2))),
 (r"\frac{\partial}{\partial x}x^{2}y",                   sp.Derivative(x**2*y, x)),
 (r"\frac{\partial^{2}}{\partial x\partial y}x^{2}y",     sp.Derivative(x**2*y, x, y)),
 (r"\frac{\partial^{2}}{\partial x^{2}}x^{2}y",           sp.Derivative(x**2*y, (x,2))),
 (r"\frac{d}{dx}x^{2}+1",                                 sp.Derivative(x**2, x)+1),
 (r"\nabla\left(x^{2}+y^{2}\right)",                      Gradiente(x**2+y**2)),
 (r"2\lim_{x\to 0}\cos\left(x\right)",                    2*sp.Limit(sp.cos(x), x, 0, "+-")),
 (r"\frac{d}{2}",                                         sp.Symbol("d", real=True)/2),   # NO es una derivada
]
for lat, esp in casos:
    try:
        got = latex_a_sympy(lat)
        ok = got == esp
    except Exception as e:
        got, ok = f"EXC {type(e).__name__}: {e}", False
    chk(lat[:58], ok, f"-> {got} | esperado {esp}")

print("\n===== 2. ERRORES CLAROS en operaciones mal escritas =====")
for lat in [r"\lim_{x}\frac{1}{x}", r"\lim_{x\to}x", r"\lim_{(x,y)\to(0)}x", r"\int x^{2}", r"\int_{0}x\,dx",
            r"\sum k", r"\sum_{k}^{3}k", r"\sum_{1}^{3}k", r"\frac{d}{dx}", r"\frac{d^{2}}{dx}x", r"\nabla",
            r"\int_{0}^{1}x\,\mathrm{d}2"]:
    try: r = latex_a_sympy(lat); print("✗ NO falló:", lat, "->", r); malos += 1
    except ErrorLatex as e: print("✓", lat[:44].ljust(46), "->", str(e)[:105])

print("\n===== 3. LECTURA EN ESPAÑOL =====")
lecturas = [
 (r"x^{2}+3x-1",                              "x al cuadrado más 3 por x menos 1."),
 (r"\frac{x^{2}-1}{x+1}",                     "la fracción con numerador x al cuadrado menos 1 y denominador x más 1."),
 (r"\frac{x}{2}",                             "x entre 2."),
 (r"\sin\left(x+1\right)",                    "seno de (x más 1)."),
 (r"\sin\left(x\right)\cos\left(x\right)",    "(seno de x) por (coseno de x)."),
 (r"\sin^{2}\left(x\right)",                  "(seno de x) al cuadrado."),
 (r"\sqrt{x^{2}+y^{2}}",                      "raíz cuadrada de (x al cuadrado más y al cuadrado)."),
 (r"\exponentialE^{-x^{2}}",                  "e elevado a (menos x al cuadrado)."),
 (r"\ln\left(x\right)",                       "logaritmo natural de x."),
 (r"\log_{2}\left(x\right)",                  "logaritmo en base 2 de x."),
 (r"\left|x-1\right|",                        "valor absoluto de (x menos 1)."),
 (r"\sin^{-1}\left(x\right)",                 "arcoseno de x."),
 (r"\operatorname{sech}\left(x\right)",       "secante hiperbólica de x."),
 (r"x^{3}",                                   "x al cubo."),
 (r"x^{5}",                                   "x a la quinta."),
 (r"x_{1}^{2}+x_{2}^{2}",                     "x sub 1 al cuadrado más x sub 2 al cuadrado."),
 (r"\sqrt[3]{x}",                             "raíz cúbica de x."),
 (r"-x^{2}+1",                                "menos x al cuadrado más 1."),
 (r"\theta+\alpha",                           None),
 (r"\begin{cases}x^{2} & x<0\\ x+1 & x\ge 0\end{cases}", None),
 (r"x^{2}+y^{2}\le 1",                        "x al cuadrado más y al cuadrado es menor o igual que 1."),
 (r"\lim_{x\to 0}\frac{\sin\left(x\right)}{x}",   None),
 (r"\lim_{x\to 0^{+}}\frac{1}{x}",            None),
 (r"\lim_{(x,y)\to(0,0)}\frac{xy}{x^{2}+y^{2}}",  None),
 (r"\int_{0}^{1}x^{2}\,\mathrm{d}x",          None),
 (r"\int_{0}^{1}\int_{0}^{x}y\,\mathrm{d}y\,\mathrm{d}x", None),
 (r"\sum_{k=1}^{\infty}\frac{1}{k^{2}}",      None),
 (r"\frac{\partial^{2}}{\partial x\partial y}x^{2}y", None),
 (r"\frac{d}{dx}x^{2}+1",                     None),
 (r"\nabla\left(x^{2}+y^{2}\right)",          None),
]
for lat, esp in lecturas:
    txt = leer_en_espanol(latex_a_sympy(lat))
    if esp is None: print("  ·", lat[:46].ljust(48), "→", txt)
    else: chk(lat[:46], txt == esp, f"\n      obtuvo:   {txt}\n      esperado: {esp}")

print("\n===== 4. CLASIFICACIÓN =====")
clas = [
 (r"x^{2}+3x",                              "funcion", "Función de 1 variable"),
 (r"x^{2}y+\sin\left(z\right)",             "funcion", "Función de 3 variables"),
 (r"5+\frac{1}{2}",                         "constante", "constante"),
 (r"x^{2}=4",                               "relacion", "Ecuación"),
 (r"x^{2}+y^{2}\le 1",                      "relacion", "Desigualdad"),
 (r"\lim_{x\to 0}x",                        "limite", "Límite bilateral"),
 (r"\lim_{x\to 0^{+}}x",                    "limite", "derecha"),
 (r"\lim_{x\to \infty}x",                   "limite", "infinito"),
 (r"\lim_{(x,y)\to(0,0)}xy",                "limite_multi", "2 variables"),
 (r"\int x\,dx",                            "integral", "indefinida"),
 (r"\int_{0}^{1}x\,dx",                     "integral", "definida"),
 (r"\int_{0}^{\infty}x\,dx",                "integral", "impropia"),
 (r"\int_{0}^{1}\int_{0}^{1}x\,dx\,dy",     "integral", "doble"),
 (r"\sum_{k=1}^{\infty}\frac{1}{k}",        "serie", "Serie infinita"),
 (r"\sum_{k=1}^{10}k",                      "suma_finita", "Suma finita"),
 (r"\prod_{k=1}^{4}k",                      "producto", "Productoria"),
 (r"\frac{d}{dx}x^{2}",                     "derivada", "Derivada"),
 (r"\frac{\partial^{2}}{\partial x\partial y}x^{2}y", "derivada", "mixta"),
 (r"\nabla x^{2}",                          "gradiente", "Gradiente"),
 (r"1+\lim_{x\to 0}x",                      "compuesta", "combina"),
 (r"\begin{cases}x & x<0\\ 1 & x\ge 0\end{cases}", "funcion", "Función"),
]
for lat, tipo, frag in clas:
    c = clasificar_entrada(latex_a_sympy(lat))
    chk(f"{lat[:40]:42} → {c['tipo']:12} «{c['etiqueta']}»", c["tipo"]==tipo and frag.lower() in (c["etiqueta"]+c["detalle"]).lower(), f"(esperaba {tipo}/{frag})")
for lat in [r"x^{2}", r"\frac{1}{x}", r"\sin\left(x\right)\cdot\exponentialE^{x}", r"\sqrt{x}+\left|x\right|", r"\ln\left(x\right)+\sin\left(x\right)", r"x^{2}y+xy^{2}"]:
    print("   tipo:", lat.ljust(44), "→", clasificar_entrada(latex_a_sympy(lat))["detalle"])

print("\n===== 5. DIAGNÓSTICOS (¿tiene sentido lo escrito?) =====")
def niveles(lat, i_imag=False):
    return [(d["nivel"], d["texto"]) for d in diagnosticar(latex_a_sympy(lat, i_imaginaria=i_imag), lat)]
esperan = [
 (r"\lim_{x\to 0}5",                          "aviso",  "no aparece"),
 (r"\lim_{x\to x}x",                          "ERRPARSE", "no puede depender"),
 (r"\lim_{x\to \infty^{+}}\frac{1}{x}",       None,     None),
 (r"\lim_{x\to 1^{+}}\frac{1}{x-1}",          "ok",     None),
 (r"\lim_{x\to 0}\frac{y}{x}",                "aviso",  "otras variables"),
 (r"\lim_{(x,y)\to(0,0)}x",                   "aviso",  "no aparece"),
 (r"\int_{0}^{1}5\,dx",                       "aviso",  "no depende"),
 (r"\int_{3}^{1}x\,dx",                       "aviso",  "mayor"),
 (r"\int_{2}^{2}x\,dx",                       "info",   "longitud 0"),
 (r"\int_{0}^{x}x\,dx",                       "error",  "no pueden depender"),
 (r"\sum_{k=1}^{5}7",                         "aviso",  "no aparece"),
 (r"\sum_{k=5}^{1}k",                         "aviso",  "vacía"),
 (r"\sum_{k=1.5}^{5}k",                       "error",  "entero"),
 (r"\sum_{k=1}^{k}k",                         "error",  "no pueden depender"),
 (r"\frac{d}{dx}y",                           "aviso",  "no depende"),
 (r"\frac{d}{dx}\left|x\right|",              "info",   "no es derivable"),
 (r"\nabla 5",                                "aviso",  "vector cero"),
 (r"\ln\left(-2\right)",                      "error",  "logaritmo"),
 (r"\arcsin\left(2\right)",                   "error",  "arcoseno"),
 (r"\sqrt{-4}",                               "error",  "índice par"),
 (r"\left(-8\right)^{\frac{1}{2}}",           "error",  "índice par"),
 (r"0^{-1}",                                  "error",  None),
 (r"\frac{1}{0}",                             "error",  "división entre cero"),
 (r"\left(-3\right)!",                        "ERRPARSE", "gamma"),
 (r"x=x",                                     "aviso",  "siempre verdadera"),
 (r"f\left(x\right)+1",                       "aviso",  "f(x)"),
 (r"x+n",                                     "info",   "n"),
 (r"x-x+y-y+3",                               None,     None),
 (r"\begin{cases}x & x<0\\ 1 & x>1\end{cases}", "aviso", "NINGÚN trozo"),
 (r"\begin{cases}x & x<2\\ 1 & x>1\end{cases}", "aviso", "traslapan"),
 (r"x^{2}+y^{2}+z^{2}+w^{2}+u^{2}",           "aviso",  "5 variables"),
 (r"\imaginaryI x",                           "aviso",  "imaginaria"),
 (r"x^{2}+3x+1",                              "ok",     None),
]
for lat, nivel, frag in esperan:
    try: d = niveles(lat)
    except ErrorLatex as e:
        chk(lat[:46].ljust(48)+"[error al leer]", nivel == "ERRPARSE" and frag.lower() in str(e).lower(), f"{e}"); continue
    except Exception as e: chk(lat, False, f"EXC {type(e).__name__}: {e}"); continue
    if nivel is None: print("  ·", lat[:46].ljust(48), "→", [f"{a}:{b[:50]}" for a,b in d] or "(sin comentarios)"); continue
    if nivel == "ok": chk(lat[:46], not any(a in ("error","aviso") for a,_ in d), f"{d}"); continue
    chk(lat[:46].ljust(48)+f"[{nivel}]", any(a==nivel and (frag is None or frag.lower() in b.lower()) for a,b in d), f"{d}")

print("\n===== 6. TEXTO PLANO SEGURO =====")
for txt, esp in [("pi/2", sp.pi/2), ("-oo", -sp.oo), ("2*sqrt(2)", 2*sp.sqrt(2)), ("3x^2+1", 3*x**2+1), ("2pi", 2*sp.pi),
                 ("(x+1)(x-1)", (x+1)*(x-1)), ("sin(pi/6)", sp.Rational(1,2)), ("e^2", sp.exp(2)), ("0.25", sp.Rational(1,4)),
                 ("log(100)", sp.Integer(2)), ("x(x+1)", x*(x+1)), ("1/3+1/6", sp.Rational(1,2)), ("x²+1", x**2+1)]:
    try: got = ascii_a_sympy(txt); chk(f"ascii «{txt}» → {got}", (got==esp) if (got.has(sp.oo) or esp.has(sp.oo) or got in (sp.oo,-sp.oo)) else sp.simplify(got-esp)==0, f"esperado {esp}")
    except Exception as e: chk(f"ascii «{txt}»", False, f"{type(e).__name__}: {e}")
print("   lista:", ascii_lista("(1, pi/2, -oo)"), "|", ascii_lista("0,1"), "|", ascii_lista("(1,2)"))
for malo in ["__import__('os')", "open('x')", "x.y", "[1,2]", "lambda: 1", "2+", "", "9**9**9**9", "print(1)", "x if 1 else 2", "'a'", "1000000!"]:
    try: r = ascii_a_sympy(malo); print("✗ NO falló:", repr(malo), "->", r); malos += 1
    except ErrorLatex as e: print("✓ rechaza", repr(malo).ljust(22), "→", str(e)[:70])
    except Exception as e: print("✗ excepción cruda", repr(malo), type(e).__name__); malos += 1

print("\n===== 7. FACTORIAL: x! = Γ(x+1) para todo real salvo enteros negativos =====")
import sympy as _sp
for lat, ok_ in [(r"\left(\frac{1}{2}\right)!", True), (r"\left(-\frac{1}{2}\right)!", True), (r"\left(-\frac{5}{2}\right)!", True),
                 (r"5!", True), (r"0!", True), (r"x!", True), (r"\left(-1\right)!", False), (r"\left(-3\right)!", False)]:
    try:
        e = latex_a_sympy(lat); errs = [d for d in diagnosticar(e, lat) if d["nivel"] == "error"]
        chk(f"{lat:34} acepta" if ok_ else f"{lat:34} DEBE rechazarse", ok_ and not errs, f"{errs}")
    except ErrorLatex as err:
        chk(f"{lat:34} " + ("acepta" if ok_ else "se rechaza con explicación de gamma"), (not ok_) and "gamma" in str(err).lower(), str(err))
chk("(1/2)! = √π/2", _sp.simplify(latex_a_sympy(r"\left(\frac{1}{2}\right)!") - _sp.sqrt(_sp.pi)/2) == 0)
chk("(−1/2)! = √π", _sp.simplify(latex_a_sympy(r"\left(-\frac{1}{2}\right)!") - _sp.sqrt(_sp.pi)) == 0)
chk("lectura de (1/2)! menciona gamma", "gamma" in leer_en_espanol(latex_a_sympy(r"\left(\frac{1}{2}\right)!")))

print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
