import sympy as sp
from interprete_latex import latex_a_sympy as LS, leer_en_espanol as L, clasificar_entrada as C, diagnosticar as D, ErrorLatex
malos = 0
def chk(n, c, extra=""):
    global malos; malos += (not c); print(("✓ " if c else "✗ ") + n + ("" if c else f"   {extra}"))
def lee(lat, *frases):
    try:
        t = L(LS(lat)).lower(); f = [x for x in frases if x.lower() not in t]; chk(f"lee  {lat[:50]:52}", not f, f"FALTA {f} en «{t[:150]}»")
    except Exception as e: chk(f"lee  {lat[:50]:52}", False, f"EXC {type(e).__name__}: {e}")
def tipo(lat, esperado, frag=None):
    try:
        c = C(LS(lat)); ok = c["tipo"] == esperado and (frag is None or frag.lower() in (c["etiqueta"] + c["detalle"]).lower())
        chk(f"tipo {lat[:50]:52}→ {c['tipo']}", ok, f"esperaba {esperado}/{frag}: «{c['etiqueta']}»")
    except Exception as e: chk(f"tipo {lat[:50]:52}", False, f"EXC {e}")
def avisa(lat, nivel, frag, nat0=False):
    try:
        d = D(LS(lat), lat, nat0); ok = any(a["nivel"] == nivel and frag.lower() in a["texto"].lower() for a in d)
        chk(f"diag {lat[:46]:48}[{nivel}]", ok, f"{[ (a['nivel'], a['texto'][:50]) for a in d]}")
    except Exception as e: chk(f"diag {lat[:46]:48}", False, f"EXC {e}")
def no_avisa(lat, niveles=("error", "aviso")):
    d = D(LS(lat), lat); malos_ = [a for a in d if a["nivel"] in niveles]; chk(f"diag {lat[:46]:48}[sin problemas]", not malos_, f"{malos_}")

print("══ LECTURA EN ESPAÑOL")
lee(r"(1,2)", "el punto (1, 2)"); lee(r"(1,2,3)", "(1, 2, 3)"); lee(r"\langle1,2\rangle", "el vector ⟨1, 2⟩")
lee(r"\langle1,2\rangle+\langle3,4\rangle", "suma", "⟨4, 6⟩"); lee(r"(4,6)-(1,2)", "va del punto (1, 2) al punto (4, 6)"); lee(r"2\langle1,2\rangle", "2 por ⟨1, 2⟩")
lee(r"\langle1,2\rangle\cdot\langle3,4\rangle", "producto punto de ⟨1, 2⟩ y ⟨3, 4⟩"); lee(r"\left\Vert\langle3,4\rangle\right\Vert", "la norma del vector ⟨3, 4⟩")
lee(r"\operatorname{d}\left((0,0),(3,4)\right)", "la distancia entre los puntos (0, 0) y (3, 4)"); lee(r"\langle1,0,0\rangle\times\langle0,1,0\rangle", "producto cruz", "perpendicular")
lee(r"1,3,\ldots,11", "progresión aritmética de diferencia 2"); lee(r"[2,4,8,\ldots,64]", "progresión geométrica de razón 2")
lee(r"[0,1]", "intervalo cerrado de 0 a 1"); lee(r"(0,1)\cup(2,3)", "unión", "intervalo abierto de 0 a 1"); lee(r"[0,\infty)", "mayores o iguales que 0")
lee(r"\{1,2,3\}", "conjunto con los elementos 1, 2, 3"); lee(r"\emptyset", "conjunto vacío"); lee(r"\mathbb{N}", "naturales"); lee(r"\mathbb{R}^{2}", "ℝ^2")
lee(r"B_{2}\left(1,2\right)", "bola abierta de centro (1, 2) y radio 2", "distancia menor"); lee(r"\overline{B}_{1}\left(0,0,0\right)", "bola cerrada", "menor o igual")
lee(r"S_{1}\left(0,0\right)", "esfera", "exactamente"); lee(r"\{x\mid x^{2}<4\}", "números x que cumplen", "x al cuadrado es menor que 4")
lee(r"\{(x,y)\mid x^{2}+y^{2}<1\}", "puntos (x, y)"); lee(r"\{2n\mid n\in\mathbb{Z}\}", "valores 2 por n", "enteros")
lee(r"3\in[0,5]", "3 pertenece al intervalo cerrado"); lee(r"7\notin[0,5]", "no pertenece"); lee(r"[0,1]\subset[0,2]", "subconjunto propio")
lee(r"p\Rightarrow q", "si p, entonces q"); lee(r"p\land q", "p y q"); lee(r"p\Leftrightarrow q", "si y solo si"); lee(r"\lnot p", "no p")
lee(r"\forall x\in\mathbb{R}:x^{2}\ge 0", "para todo x", "se cumple que x al cuadrado es mayor o igual que 0")
lee(r"\exists x:x^{2}=4", "existe x real tal que x al cuadrado es igual a 4"); lee(r"\nexists x\in\mathbb{R}:x^{2}<0", "no existe x")
lee(r"p\Rightarrow q,p\therefore q", "argumento", "premisas", "conclusión"); lee(r"f\left(x\right)=x^{2}+1", "la función f", "x al cuadrado más 1")
lee(r"\left(x\mapsto x^{2}\right)\circ\left(x\mapsto x+1\right)", "composición"); lee(r"17\equiv 2\pmod{5}", "congruente", "módulo 5"); lee(r"3\mid 12", "divide a 12")
lee(r"x\approx 3", "aproximadamente"); lee(r"a\equiv b", "equivalente"); lee(r"x=\pm2", "x es igual a"); lee(r"\operatorname{int}\left(B_{1}\left(0,0\right)\right)", "el interior de")
lee(r"\partial B_{1}\left(0,0\right)", "la frontera de"); lee(r"\left(x^{3}\right)^{\prime}", "derivada"); lee(r"\left(\frac{1}{2}\right)!", "gamma")

print("\n══ CLASIFICACIÓN")
for lat, t, f in [(r"(1,2)", "punto", "ℝ^2"), (r"\langle1,2,3\rangle", "vector", "ℝ^3"), (r"[1,2,3]", "lista", "3 elemento"), (r"1,3,\ldots,11", "lista", "aritmética"),
                  (r"[0,1]", "conjunto", "intervalo"), (r"[0,1]\cup[2,3]", "conjunto", "unión"), (r"\{1,2\}", "conjunto", "finito"), (r"\mathbb{R}^{3}", "conjunto", "espacio"),
                  (r"B_{1}\left(0,0\right)", "conjunto", "bola abierta"), (r"\overline{B}_{1}\left(0,0\right)", "conjunto", "cerrada"), (r"S_{1}\left(0,0\right)", "conjunto", "esfera"),
                  (r"\{(x,y)\mid x>y\}", "conjunto", "ℝ^2"), (r"\{x\mid x>0\}", "conjunto", "condición"), (r"\{2n\mid n\in\mathbb{N}\}", "conjunto", "valores"),
                  (r"\operatorname{cl}\left(\left[0,1\right)\right)", "conjunto", "topológica"), (r"\mathbb{N}", "conjunto", "naturales"),
                  (r"p\Rightarrow q", "logica", None), (r"\left(p\land q\right)\lor r", "logica", "proposicional"), (r"\lnot\left(x>0\right)", "relacion", None),
                  (r"x>0\Rightarrow x^{2}>0", "logica", "reales"), (r"\forall x:x^{2}\ge 0", "cuantificada", "universal"), (r"\exists x:x>0", "cuantificada", "existencial"),
                  (r"p\Rightarrow q,p\therefore q", "argumento", "premisa"), (r"3\in[0,5]", "comparacion", "pertenencia"), (r"x\in[0,1]", "relacion", "pertenencia"),
                  (r"[0,1]\subset[0,2]", "comparacion", "conjuntos"), (r"17\equiv 2\pmod{5}", "comparacion", "congruencia"), (r"3\mid 12", "comparacion", "divisibilidad"),
                  (r"x\approx 3", "comparacion", "aproxim"), (r"a\equiv b", "comparacion", "equivalencia"), (r"f\left(x\right)=x^{2}", "funcion", "1 variable"),
                  (r"\left(x,y\right)\mapsto x^{2}+y^{2}", "funcion", "2 variables"), (r"\left(x\mapsto x^{2}\right)\circ\left(x\mapsto x+1\right)", "funcion", "1 variable"),
                  (r"\langle1,2\rangle\cdot\langle3,4\rangle", "vectorial", None), (r"\left\Vert\langle3,4\rangle\right\Vert", "vectorial", None), (r"\operatorname{d}\left((0,0),(3,4)\right)", "vectorial", None)]:
    tipo(lat, t, f)
c = C(LS(r"g\left(x,y\right)=x^{2}+y")); chk("la función definida conserva sus variables en orden", c["variables"] == list(LS(r"g\left(x,y\right)=x^{2}+y").vars))

print("\n══ COMPROBACIONES DE SENTIDO")
avisa(r"B_{0}\left(0,0\right)", "aviso", "vacía"); avisa(r"\overline{B}_{0}\left(0,0\right)", "aviso", "un solo punto"); avisa(r"\langle0,0\rangle", "info", "vector cero")
avisa(r"(1,2)", "info", "intervalo abierto"); avisa(r"\{(x,y)\mid x>0\}", "aviso", "libres"); avisa(r"[3,1]", "aviso", "vacío"); avisa(r"[0,\infty]", "info", "no es un número real")
avisa(r"\mathbb{N}", "info", "ℕ se toma como"); avisa(r"\forall x\in\mathbb{R}:y>0", "aviso", "no aparece"); avisa(r"\forall x\in\mathbb{R}:y>0", "aviso", "sin cuantificar")
avisa(r"0\mid 5", "error", "no divide"); avisa(r"2.5\mid 5", "aviso", "enteros"); avisa(r"7\equiv 2\pmod{-3}", "error", "módulo")
avisa(r"p\lor\lnot p", "info", "tautología"); avisa(r"p\land\lnot p", "info", "contradicción"); avisa(r"p\land\left(x>0\right)", "aviso", "mezclar")
avisa(r"x\approx 3", "info", "0.1 %"); avisa(r"f\left(x\right)=5", "aviso", "no depende"); avisa(r"g\left(x,y\right)=x^{2}+a", "aviso", "parámetros")
avisa(r"1,2,2,3", "info", "repetidos"); avisa(r"[0,1]\subset B_{1}\left(0,0\right)", "error", "espacios distintos"); avisa(r"\nexists x:x>0", "info", "equivale")
avisa(r"\mathbb{R}^{n}", "info", "simbólico") if False else None
avisa(r"\left(\frac{1}{2}\right)!", "info", "gamma"); avisa(r"\left\Vert\langle0,0\rangle\right\Vert", "info", "vector cero")
no_avisa(r"\{(x,y)\mid x^{2}+y^{2}<1\}"); no_avisa(r"B_{1}\left(0,0\right)"); no_avisa(r"[0,1]\cup[2,3]"); no_avisa(r"p\Rightarrow q"); no_avisa(r"\forall x\in\mathbb{R}:x^{2}\ge 0")
no_avisa(r"3\in[0,5]"); no_avisa(r"\left(x\mapsto x^{2}\right)\circ\left(x\mapsto x+1\right)")
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
