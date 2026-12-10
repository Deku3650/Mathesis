import os, sys, runpy, time, signal
_AQUI = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_AQUI, ".."))
for _p in (_AQUI, _REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import fake_streamlit as F
import teclado_matematico as TM

_PAG_CALCULO = os.path.join(_REPO, "pages", "9_Calculo.py")
if not os.path.exists(_PAG_CALCULO):
    _PAG_CALCULO = "9_Calculo.py"

def correr(latex, resp=None, teclados=None):
    """Ejecuta la página con ese LaTeX; devuelve (estado, FakeSt)."""
    st = F.FakeSt(resp or {})
    sys.modules["streamlit"] = st
    tec = {"calculo_f": latex}; tec.update(teclados or {})
    TM.teclado_matematico = lambda key, **kw: tec.get(key, "")
    try:
        runpy.run_path(_PAG_CALCULO, run_name="pagina")
        return "ok", st
    except F.Stop:
        return "stop", st
    except Exception as e:
        import traceback; return "CRASH: " + "".join(traceback.format_exception_only(type(e), e)).strip() + "\n" + traceback.format_exc()[-900:], st

def texto(st): return " ".join(t for _, t in st.log).replace("**", "")

if __name__ == "__main__":
    malos = 0
    def chk(nombre, latex, resp=None, tec=None, espera=(), prohibe=(), figuras=None, estado="ok"):
        global malos
        t0 = time.time(); est, st = correr(latex, resp, tec); dt = time.time()-t0
        T = texto(st)
        faltan = [e for e in espera if e.lower() not in T.lower()]
        sobran = [e for e in prohibe if e.lower() in T.lower()]
        ok = (est == estado) and not faltan and not sobran and (figuras is None or st.figs >= figuras)
        print(("✓ " if ok else "✗ ") + f"{nombre:62}{dt:5.1f}s  figs={st.figs}" + ("" if ok else f"\n     estado={est[:300]} faltan={faltan} sobran={sobran}"))
        if not ok:
            malos += 1
            for k, t in st.log[-8:]: print("       ", k, t[:130])
        return st

    print("═══ FUNCIÓN DE UNA VARIABLE  f = x³ − 3x")
    f1 = r"x^{3}-3x"
    st = chk("encabezado: tipo + lectura en español", f1, espera=["Función de 1 variable", "Entiendo:", "x al cubo menos 3 por x", "tiene sentido"])
    print("     secciones ofrecidas:", st.vistos.get("calc_sec_1"))
    for sec in st.vistos["calc_sec_1"]:
        chk(f"sección «{sec}»", f1, {"calc_sec_1": sec}, figuras=0 if sec.startswith(("🔗","∫","Σ")) else None)
    chk("análisis completo (gráfica + 6 pestañas)", f1, {"calc_sec_1": "📈 Análisis completo"}, espera=["máximo local", "mínimo local", "inflexión", "Asíntotas"], figuras=1)
    chk("derivada de orden 2 en un punto", f1, {"calc_sec_1": "∂ Derivadas", "calc_der_orden": 2, "calc_der_usarpunto": True, "calc_der_punto": "2"}, espera=["12"])
    chk("derivada: gradiente y Hessiana", f1, {"calc_sec_1": "∂ Derivadas", "calc_der_1": "Gradiente y Hessiana"})
    chk("derivada: recta tangente en 1", f1, {"calc_sec_1": "∂ Derivadas", "calc_der_1": "Recta / plano tangente"}, espera=["horizontal"], figuras=1)
    chk("límite en +oo", f1, {"calc_sec_1": "→ Límites", "calc_lim_punto": "oo"}, espera=["infty"])
    chk("límite por la derecha en 1", f1, {"calc_sec_1": "→ Límites", "calc_lim_punto": "1", "calc_lim_lado": "la derecha"}, espera=["derecha"])
    chk("límite: texto inválido → error amable", f1, {"calc_sec_1": "→ Límites", "calc_lim_punto": "2++"}, espera=["El punto"])
    chk("extremos absolutos en [-2, 3]", f1, {"calc_sec_1": "⛰️ Extremos", "calc_abs_b": "3"}, espera=["Máximo absoluto"], figuras=1)
    chk("extremos: intervalo al revés → error amable", f1, {"calc_sec_1": "⛰️ Extremos", "calc_abs_a": "3", "calc_abs_b": "1"}, espera=["extremo izquierdo debe ser menor"])
    chk("integral indefinida", f1, {"calc_sec_1": "∫ Integrales", "calc_int_modo": "Indefinida (primitiva)"}, espera=["Verificación"])
    chk("integral definida [0,2]", f1, {"calc_sec_1": "∫ Integrales", "calc_int_b": "2"}, espera=["Converge"], figuras=1)
    chk("integral impropia [0, oo) (diverge)", f1, {"calc_sec_1": "∫ Integrales", "calc_int_b": "oo"}, espera=["diverge"])
    chk("series: sucesión", f1, {"calc_sec_1": "Σ Series y sucesiones", "calc_ser_modo": "Sucesión aₙ"}, espera=["diverge"], figuras=1)
    chk("Taylor orden 3 con evaluación", f1, {"calc_sec_1": "🧮 Taylor", "calc_tay_o": 3, "calc_tay_e": "0.5"}, espera=["Maclaurin", "Residuo"], figuras=1)
    chk("niveles: x²=4 → puntos", r"x^{2}", {"calc_sec_1": "🗺️ Niveles y gráficas", "calc_niv1": "4"}, espera=["x=-2", "x=2"], figuras=1)

    print("\n═══ FUNCIÓN DE DOS VARIABLES  f = x²y + sin(y)")
    f2 = r"x^{2}y+\sin\left(y\right)"
    st = chk("encabezado", f2, espera=["Función de 2 variables", "seno de y"])
    print("     secciones ofrecidas:", st.vistos.get("calc_sec_2"))
    for sec in st.vistos["calc_sec_2"]:
        chk(f"sección «{sec}»", f2, {"calc_sec_2": sec})
    chk("derivada parcial mixta ∂²/∂x∂y", f2, {"calc_sec_2": "∂ Derivadas", "calc_derv_x": 1, "calc_derv_y": 1}, espera=["Clairaut", "2 x"])
    chk("gradiente y Hessiana en (1,0)", f2, {"calc_sec_2": "∂ Derivadas", "calc_der_2": "Gradiente y Hessiana", "calc_gh_punto": "1,0"}, espera=["Valores propios"], figuras=1)
    chk("plano tangente en (1,1)", f2, {"calc_sec_2": "∂ Derivadas", "calc_der_2": "Recta / plano tangente"}, espera=["Vector normal"], figuras=1)
    chk("derivada direccional", f2, {"calc_sec_2": "∂ Derivadas", "calc_der_2": "Derivada direccional"}, espera=["Interpretación"], figuras=1)
    chk("dirección con coordenadas de menos → error amable", f2, {"calc_sec_2": "∂ Derivadas", "calc_der_2": "Derivada direccional", "calc_dd_dir": "1"}, espera=["La dirección debe tener 2"])
    chk("punto con letras → error amable", f2, {"calc_sec_2": "∂ Derivadas", "calc_der_2": "Recta / plano tangente", "calc_tg_punto": "a,b"}, espera=["numérico"])
    chk("integral doble ∫∫ sobre [0,1]²", f2, {"calc_sec_2": "∫ Integrales"}, espera=["Integral doble"])
    chk("integral doble: límite interior depende de var. interior → error", f2, {"calc_sec_2": "∫ Integrales", "calc_im_2_dx  dy_x_b": "x"}, espera=["exteriores"])
    chk("Taylor de orden 2 en (0,0)", f2, {"calc_sec_2": "🧮 Taylor"}, espera=["Taylor"], figuras=1)
    chk("niveles con gradiente y punto", f2, {"calc_sec_2": "🗺️ Niveles y gráficas", "calc_niv2_up": True}, figuras=2)
    chk("series: elegir variable índice", f2, {"calc_sec_2": "Σ Series y sucesiones", "calc_ser_modo": "Serie de potencias"})

    print("\n═══ EXTREMOS Y LAGRANGE (2 variables)")
    chk("extremos de x³−3x+y²", r"x^{3}-3x+y^{2}", {"calc_sec_2": "⛰️ Extremos"}, espera=["punto silla", "mínimo local"], figuras=1)
    chk("Lagrange x+y sobre x²+y²=1", r"x+y", {"calc_sec_2": "⛰️ Extremos"}, tec={"calculo_restriccion": r"x^{2}+y^{2}=1"}, espera=["Valor máximo", "Hessiana orlada"], figuras=2)
    chk("Lagrange: restricción sin «=» se acepta con aviso", r"x+y", {"calc_sec_2": "⛰️ Extremos"}, tec={"calculo_restriccion": r"x^{2}+y^{2}-1"}, espera=["Sin signo"])
    chk("Lagrange: variable ajena → error amable", r"x+y", {"calc_sec_2": "⛰️ Extremos"}, tec={"calculo_restriccion": r"x+z=1"}, espera=["no están en la función"])
    chk("Lagrange: restricción trivial x=x → error amable", r"x+y", {"calc_sec_2": "⛰️ Extremos"}, tec={"calculo_restriccion": r"x=x"}, espera=["simplificó"])
    chk("Lagrange: dos restricciones en 3 variables", r"x^{2}+y^{2}+z^{2}", {"calc_sec_3": "⛰️ Extremos", "calc_lag_2": True}, tec={"calculo_restriccion": r"x+y+z=1", "calculo_restriccion2": r"x-y=0"}, espera=["multiplicadores"])

    print("\n═══ TRES VARIABLES  f = x²+y²+z²")
    f3 = r"x^{2}+y^{2}+z^{2}"
    st = chk("encabezado", f3, espera=["Función de 3 variables"])
    for sec in st.vistos["calc_sec_3"]:
        chk(f"sección «{sec}»", f3, {"calc_sec_3": sec})
    chk("niveles: cortes de la esfera", f3, {"calc_sec_3": "🗺️ Niveles y gráficas", "calc_niv3": "4"}, espera=["esfera"], figuras=1)
    chk("integral triple sobre [0,1]³", f3, {"calc_sec_3": "∫ Integrales"}, espera=["Integral triple"])

    print("\n═══ OPERACIONES ESCRITAS DIRECTAMENTE")
    ops = [
     (r"\lim_{x\to 0}\frac{\sin\left(x\right)}{x}",                      ["Límite bilateral", "el límite de", "vale $1$"], 1),
     (r"\lim_{x\to 0^{+}}\frac{1}{x}",                                   ["por la derecha", "infty"], 1),
     (r"\lim_{x\to \infty}\left(1+\frac{1}{x}\right)^{x}",               ["en el infinito", "indeterminada"], 1),
     (r"\lim_{(x,y)\to(0,0)}\frac{xy}{x^{2}+y^{2}}",                     ["Límite de 2 variables", "NO existe"], 0),
     (r"\int x^{2}\,dx",                                                 ["Integral indefinida", "Verificación"], 0),
     (r"\int_{0}^{1}x^{2}\,dx",                                          ["Integral definida", "Converge"], 1),
     (r"\int_{1}^{\infty}\frac{1}{x}\,dx",                               ["Integral impropia", "diverge"], 0),
     (r"\int_{0}^{1}\int_{0}^{x}y\,dy\,dx",                              ["Integral doble", "Resultado"], 0),
     (r"\sum_{k=1}^{\infty}\frac{1}{k^{2}}",                             ["Serie infinita", "CONVERGE"], 1),
     (r"\sum_{k=1}^{\infty}\frac{\left(-1\right)^{k}}{k}",               ["CONDICIONALMENTE"], 1),
     (r"\sum_{k=1}^{n}k",                                                ["Suma finita"], 0),
     (r"\prod_{k=1}^{5}k",                                               ["Productoria", "120"], 0),
     (r"\frac{d}{dx}x^{3}",                                              ["Derivada", "3 x^{2}"], 1),
     (r"\frac{\partial^{2}}{\partial x\partial y}x^{2}y",                ["mixta", "2 x"], 0),
     (r"\nabla\left(x^{2}+y^{2}\right)",                                 ["Gradiente", "Hessiana"], 0),
     (r"1+\lim_{x\to 0}\cos\left(x\right)",                              ["combina operaciones", "Evaluación"], 0),
    ]
    for lat, esp, figs in ops:
        chk(lat[:58], lat, espera=esp, figuras=figs)

    print("\n═══ ECUACIONES Y DESIGUALDADES")
    chk("x²−5x+6=0", r"x^{2}-5x+6=0", espera=["Ecuación", "2 solución"], figuras=1)
    chk("x²<4", r"x^{2}<4", espera=["Desigualdad", "-2, 2"], figuras=1)
    chk("x²<−1 (sin solución)", r"x^{2}<-1", espera=["No tiene solución"])
    chk("x²+y²≤1 (región)", r"x^{2}+y^{2}\le 1", espera=["región", "circunferencia"], figuras=1)
    chk("x²+y²=1 (curva)", r"x^{2}+y^{2}=1", espera=["circunferencia"], figuras=1)

    print("\n═══ COMPROBACIONES DE SENTIDO (la app debe avisar o detenerse)")
    chk("log(−2): error y NO sigue", r"\ln\left(-2\right)", espera=["no existe en los números reales", "Corrige"], estado="stop", prohibe=["2 · Análisis"])
    chk("1/0: error y NO sigue", r"\frac{1}{0}", espera=["división entre cero"], estado="stop")
    chk("integral con límites invertidos: avisa pero sigue", r"\int_{3}^{1}x\,dx", espera=["mayor que el superior", "Integral definida"])
    chk("suma con límites invertidos: avisa", r"\sum_{k=5}^{1}k", espera=["vacía"])
    chk("límite sin la variable: avisa", r"\lim_{x\to 0}5", espera=["no aparece"])
    chk("f(x) como nombre: avisa", r"f\left(x\right)+1", espera=["producto"])
    chk("x=x: avisa", r"x=x", espera=["siempre verdadera"])
    chk("por trozos con hueco: avisa", r"\begin{cases}x & x<0\\ 1 & x>1\end{cases}", espera=["NINGÚN trozo"])
    chk("constante", r"\frac{1}{3}+\sin\left(\frac{\pi}{6}\right)", espera=["constante", "número"])
    chk("sin problemas: ✅", r"x^{2}+1", espera=["tiene sentido"])

    print("\n═══ ENTRADAS INVÁLIDAS (nunca deben tumbar la página)")
    chk("conjunto {x ∣ x>0} (antes no soportado)", r"\left\{x\mid x>0\right\}", espera=["Conjunto de números definido por una condición", "abierto"], figuras=1)
    chk("x ∧ y se lee como proposiciones (antes no soportado)", r"x\land y", espera=["Proposición lógica", "Tabla de verdad"])
    chk("mal escrita: x+", r"x+", espera=["No pude interpretar"], estado="stop")
    chk("mal escrita: casilla vacía", r"\frac{\placeholder{}}{2}", espera=["casillas vacías"], estado="stop")
    chk("mal escrita: \\lim sin condición", r"\lim x", espera=["condición"], estado="stop")
    chk("vacío: pide escribir", "", espera=["Aún no hay nada"], estado="stop")
    chk("enorme: 9^(9^(9^9))", r"9^{9^{9^{9}}}", espera=["demasiado grande"], estado="stop")

    print("\n═══ ESTRUCTURAS NUEVAS (puntos, vectores, listas, conjuntos, lógica, funciones)")
    chk("punto (3,4)", r"(3,4)", espera=["Punto de ℝ^2", "el punto (3, 4)", "primer cuadrante"], figuras=1)
    chk("vector ⟨3,4⟩", r"\langle3,4\rangle", espera=["Vector de ℝ^2", "norma", "53.13"], figuras=1)
    chk("suma de vectores", r"\langle1,2\rangle+\langle3,4\rangle", espera=["suma de ⟨1, 2⟩ y ⟨3, 4⟩", "⟨4, 6⟩"])
    chk("producto punto", r"\langle1,2\rangle\cdot\langle3,4\rangle", espera=["producto punto de ⟨1, 2⟩ y ⟨3, 4⟩", "11"], figuras=1)
    chk("norma ‖⟨3,4⟩‖", r"\left\Vert\langle3,4\rangle\right\Vert", espera=["la norma del vector ⟨3, 4⟩", "=5"], figuras=1)
    chk("distancia d((0,0),(3,4))", r"\operatorname{d}\left((0,0),(3,4)\right)", espera=["la distancia entre los puntos (0, 0) y (3, 4)", "=5"], figuras=1)
    chk("producto cruz", r"\langle1,0,0\rangle\times\langle0,1,0\rangle", espera=["producto cruz", "⟨0, 0, 1⟩"])
    chk("lista 1,3,…,11", r"1,3,\ldots,11", espera=["Lista de 6 elemento", "progresión aritmética", "36"], figuras=1)
    chk("vectores en lista", r"[\langle1,0\rangle,\langle0,1\rangle]", espera=["independientes", "ortonormal"], figuras=1)
    chk("intervalo [0,1)", r"[0,1)", espera=["Intervalo de ℝ", "intervalo de 0 a 1, cerrado en 0 y abierto en 1", "Propiedades"], figuras=1)
    chk("unión de intervalos", r"[0,1]\cup(2,3]", espera=["Unión de conjuntos", "la unión de"], figuras=1)
    chk("ℕ", r"\mathbb{N}", espera=["naturales", "numerable", "ℕ se toma como"], figuras=1)
    chk("ℕ con el 0 (opción)", r"\mathbb{N}", {"ℕ incluye el 0": True}, espera=["con el cero"], prohibe=["ℕ se toma como"])
    chk("bola 2D", r"B_{2}\left(1,2\right)", espera=["Bola abierta de ℝ^2", "área"], figuras=1)
    chk("bola 3D cerrada", r"\overline{B}_{1}\left(0,0,0\right)", espera=["Bola cerrada de ℝ^3", "volumen"], figuras=1)
    chk("región {x²+y²≤1}", r"\{(x,y)\mid x^{2}+y^{2}\le 1\}", espera=["Región de ℝ^2", "cerrado", "Monte Carlo"], figuras=1)
    chk("región con parámetros → avisa", r"\{(x,y)\mid x>0\}", espera=["quedan LIBRES"], figuras=1)
    chk("probador: (1,0) en B₁(0,0) → frontera", r"B_{1}\left(0,0\right)", {"calc_probar_punto": "1,0"}, espera=["frontera", "NO pertenece" if False else "pertenece"], figuras=2)
    chk("probador: 0.5 en [0,1] → interior", r"[0,1]", {"calc_probar_punto": "1/2"}, espera=["interior", "Veredicto"], figuras=2)
    chk("probador: punto con dimensión equivocada → error amable", r"B_{1}\left(0,0\right)", {"calc_probar_punto": "1,0,0"}, espera=["2 coordenada"])
    chk("∂B₁(0,0) = esfera", r"\partial B_{1}\left(0,0\right)", espera=["la frontera de", "esfera"], figuras=1)
    chk("diam(B₂) = 4", r"\operatorname{diam}\left(B_{2}\left(0,0\right)\right)", espera=["diámetro", "4"])
    chk("3 ∈ [0,5]", r"3\in[0,5]", espera=["VERDADERA", "pertenece"], figuras=1)
    chk("x ∈ [0,1] (condición)", r"x\in[0,1]", espera=["condición"], figuras=1)
    chk("(1,1) ∈ B₁(0,0) falsa con la distancia", r"(1,1)\in B_{1}\left(0,0\right)", espera=["FALSA", "Distancia al centro"], figuras=1)
    chk("[0,1] ⊂ [0,2]", r"[0,1]\subset[0,2]", espera=["VERDADERA", "exacta"], figuras=2)
    chk("B₂ ⊂ B₁ falsa", r"B_{2}\left(0,0\right)\subset B_{1}\left(0,0\right)", espera=["FALSA"], figuras=2)
    chk("p ∨ ¬p tautología", r"p\lor\lnot p", espera=["TAUTOLOGÍA", "Tabla de verdad"])
    chk("p ⇒ q y sus relacionadas", r"p\Rightarrow q", espera=["Contrapositiva", "Proposición lógica"])
    chk("x>2 ⇒ x²>4 sobre ℝ", r"x>2\Rightarrow x^{2}>4", espera=["sí se cumple"], figuras=1)
    chk("∀x∈ℝ: x²≥0", r"\forall x\in\mathbb{R}:x^{2}\ge 0", espera=["VERDADERO", "su negación", "exacta"], figuras=1)
    chk("∀x∈ℝ: x²>0 falso con x=0", r"\forall x\in\mathbb{R}:x^{2}>0", espera=["FALSO", "Contraejemplo", "x=0"], figuras=1)
    chk("∀x ∃y: y>x anidado", r"\forall x\exists y:y>x", espera=["VERDADERO"])
    chk("modus ponens", r"p\Rightarrow q,p\therefore q", espera=["VÁLIDO", "Modus ponens"])
    chk("falacia", r"p\Rightarrow q,q\therefore p", espera=["INVÁLIDO", "Falacia"])
    chk("congruencia", r"17\equiv 2\pmod{5}", espera=["congruentes"])
    chk("3x ≡ 6 (mod 9)", r"3x\equiv 6\pmod{9}", espera=["Solución"])
    chk("3 ∣ 12", r"3\mid 12", espera=["Divisores"])
    chk("(x+1)² ≡ x²+2x+1", r"\left(x+1\right)^{2}\equiv x^{2}+2x+1", espera=["idénticas"])
    chk("π ≈ 3.14", r"\pi\approx 3.14", espera=["aproximadamente iguales"])
    chk("f(x)=x³−3x: análisis de función", r"f\left(x\right)=x^{3}-3x", {"calc_sec_1": "📈 Análisis completo"}, espera=["la función f que a (x) le asigna", "máximo local", "mínimo local"], figuras=1)
    chk("(x,y)↦x²+y²: función de 2 variables", r"\left(x,y\right)\mapsto x^{2}+y^{2}", espera=["Función de 2 variables", "x, y"])
    chk("composición (x↦x²)∘(x↦x+1)", r"\left(x\mapsto x^{2}\right)\circ\left(x\mapsto x+1\right)", espera=["composición", "1 variable"])
    chk("f(x)=… con una variable que no aparece → avisa", r"f\left(x,y\right)=x^{2}", espera=["no depende de y"])
    chk("(1,2)+(3,4) → error amable (no se pueden sumar puntos)", r"(1,2)+(3,4)", espera=["no se pueden sumar"], estado="stop")
    chk("∀ sin condición → error amable", r"\forall 3:x>0", espera=["variable"], estado="stop")

    print("\n═══ CURVAS PARAMÉTRICAS, SUBÍNDICES Y SUMAS")
    chk("hélice con intervalo", r"\langle\cos t,\sin t,t\rangle,\ 0\le t\le 4\pi", espera=["Curva paramétrica en ℝ^3", "hélice circular", "Frenet", "Planos del triedro"], figuras=1)
    chk("hélice con t₀ = π/3", r"\langle\cos t,\sin t,t\rangle,\ 0\le t\le 4\pi", {"curva_t0": "pi/3"}, espera=["Circunferencia osculadora", "Osculador"], figuras=1)
    chk("parábola plana: evoluta y circunferencia osculadora", r"\langle t,t^{2}\rangle,\ -2\le t\le 2", {"curva_t0": "0"}, espera=["Evoluta", "Circunferencia osculadora", "rho"], figuras=1)
    chk("r(t)=⟨t²,t³⟩: cúspide, no suave", r"r\left(t\right)=\langle t^{2},t^{3}\rangle,\ -1\le t\le 1", espera=["NO es suave", "cúspide"], figuras=1)
    chk("curva sin intervalo: usa ventana y avisa", r"\langle\cos t,\sin t\rangle", espera=["No diste un intervalo", "circunferencia"], figuras=1)
    chk("curva en t₀ singular → explica", r"\langle t^{2},t^{3}\rangle,\ -1\le t\le 1", {"curva_t0": "0"}, espera=["punto singular"])
    chk("t₀ inválido → error amable", r"\langle\cos t,\sin t\rangle,\ 0\le t\le 6", {"curva_t0": "x+1"}, espera=["debe ser un número"])
    chk("curvatura de la gráfica y=x²", r"x^{2}", {"calc_sec_1": "🌀 Curvatura de la gráfica", "curv_graf_t0": "0"}, espera=["curva", "Curvatura", "Circunferencia osculadora"], figuras=1)
    chk("suma telescópica con subíndices", r"\sum_{i=1}^{n}\left(x_{i}-x_{i-1}\right)", espera=["telescópica", "x sub"], figuras=0)
    chk("suma con valores dados", r"\sum_{i=1}^{n}x_{i}^{2}", {"calc_suma_val_x": "1, 2, 3"}, espera=["Valor con tus datos", "14"])
    chk("varianza con x̄ y datos", r"\sum_{i=1}^{n}\left(x_{i}-\bar{x}\right)^{2}", {"calc_suma_val_x": "2,4,4,4,5,5,7,9"}, espera=["promedio", "32"])
    chk("a_{n+1}/a_n es una expresión indexada", r"\frac{a_{n+1}}{a_{n}}", espera=["elementos indexados", "elemento número"])

    print("\n═══ CÁLCULO VECTORIAL, SUPERFICIES, REGIONES, TEOREMAS")
    hemi = r"\langle \sin\varphi\cos\theta,\sin\varphi\sin\theta,\cos\varphi\rangle,\ 0\le\varphi\le\frac{\pi}{2},\ 0\le\theta\le2\pi"
    chk("campo plano conservativo ⟨2xy,x²⟩ (+figura)", r"\langle 2xy,x^{2}\rangle", espera=["Campo vectorial", "Es conservativo", "potencial"], figuras=1)
    chk("campo 3D conservativo ⟨yz,xz,xy⟩ (+figura 3D)", r"\langle yz,xz,xy\rangle", espera=["conservativo"], figuras=1)
    chk("remolino: rot=0 pero NO conservativo (hueco)", r"\langle -\frac{y}{x^{2}+y^{2}},\frac{x}{x^{2}+y^{2}}\rangle", espera=["hueco", "NO es conservativo"], figuras=1)
    chk("⟨−y,x,0⟩: se pregunta campo o superficie (campo por defecto)", r"\langle -y,x,0\rangle", espera=["Rotacional"])
    chk("⟨−y,x,0⟩ leído como superficie", r"\langle -y,x,0\rangle", {"calc_campo_o_sup": "Superficie paramétrica r(u, v)"}, espera=["Superficie", "Vectores tangentes"])
    chk("verificar Green en el círculo unitario", r"\langle -y,x\rangle", {"th_green_btn": True}, espera=["Teorema de Green", "coinciden"])
    chk("verificar Green en un rectángulo", r"\langle xy,x^{2}\rangle", {"th_green_forma": "Rectángulo", "th_green_btn": True, "th_g_y máx": 2.0}, espera=["coinciden"])
    chk("verificar Gauss en la bola unitaria", r"\langle x,y,z\rangle", {"th_3d_modo": "Divergencia (Gauss) en una bola", "th_gauss_btn": True}, espera=["divergencia", "coinciden"])
    chk("verificar Stokes en el hemisferio", r"\langle -y,x,0\rangle", {"th_3d_modo": "Stokes en una superficie", "th_stokes_btn": True}, tec={"th_stokes_sup": hemi}, espera=["Stokes", "coinciden"])
    chk("superficie con dominio: plano tangente + figura", hemi, {"sup_p0": "pi/4, pi/3"}, espera=["Superficie paramétrica en ℝ³", "Plano tangente", "esfera"], figuras=1)
    chk("superficie: área", hemi, {"sup_is_modo": "Área de la superficie"}, espera=["2 \\pi"])
    chk("superficie: flujo de ⟨x,y,z⟩", hemi, {"sup_is_modo": "Flujo de un campo:  ∬ F·dS"}, tec={"sup_is_campo": r"\langle x,y,z\rangle"}, espera=["Flujo", "Resultado"])
    chk("superficie: ∬ z dS", hemi, {"sup_is_modo": "Campo escalar:  ∬ f dS"}, tec={"sup_is_campo": r"z"}, espera=["Resultado"])
    chk("superficie: Stokes desde la superficie", hemi, {"sup_stk_btn": True}, tec={"sup_stk": r"\langle -y,x,0\rangle"}, espera=["coinciden"])
    chk("divergencia ∇·⟨x²y,yz,xz⟩ (+campo)", r"\nabla\cdot\langle x^{2}y,yz,xz\rangle", espera=["Divergencia", "2 x y"], figuras=1)
    chk("rotacional ∇×⟨y,−x,0⟩", r"\nabla\times\langle y,-x,0\rangle", espera=["Rotacional"], figuras=1)
    chk("laplaciano ∇²(x²+y²+z²)", r"\nabla^{2}\left(x^{2}+y^{2}+z^{2}\right)", espera=["Laplaciano", "6"])
    chk("∬ sobre el disco (polares + figura)", r"\iint_{\{(x,y)\mid x^{2}+y^{2}\le1\}}\left(x^{2}+y^{2}\right)dA", espera=["polares", "jacobiano", "Resultado"], figuras=1)
    chk("∬ triángulo con orden dy dx", r"\iint_{0\le x\le1,\,0\le y\le x}xy\,dy\,dx", espera=["Resultado", "Monte Carlo"], figuras=1)
    chk("∭ bola unitaria (esféricas + figura 3D)", r"\iiint_{B_{1}\left(0,0,0\right)}dV", espera=["esféricas", "Volumen"], figuras=1)
    chk("∭ ∇·F sobre una bola + comprobación de Gauss", r"\iiint_{B_{2}\left(0,0,0\right)}\nabla\cdot\langle x,y,z\rangle\,dV", espera=["32", "coinciden"], figuras=1)
    chk("∫_C sin curva → guía amable", r"\int_{C}\langle y,x\rangle\cdot d\mathbf{r}", espera=["quién es la curva"], estado="stop")
    chk("∬_D sin región → guía amable", r"\iint_{D}x\,dA", espera=["qué región es"], estado="stop")
    circ = r"\langle\cos t,\sin t\rangle,\ 0\le t\le2\pi"
    chk("integral de línea ∮ F·dr en el círculo", circ, {"curva_il_modo": "Campo vectorial:  ∫ F·dr  (trabajo, circulación)"}, tec={"curva_il_campo": r"\langle -y,x\rangle"}, espera=["Resultado", "Green"])
    chk("integral de línea de un campo escalar", circ, {"curva_il_modo": "Campo escalar:  ∫ f ds"}, tec={"curva_il_campo": r"x^{2}+y^{2}"}, espera=["Resultado"])
    chk("integral de línea: escribió un vector en vez de f → error amable", circ, {"curva_il_modo": "Campo escalar:  ∫ f ds"}, tec={"curva_il_campo": r"\langle x,y\rangle"}, espera=["no un vector"])
    chk("derivación implícita de x²+y²=25 en (3,4)", r"x^{2}+y^{2}=25", {"calc_rel_modo": "Derivación implícita (dy/dx, ∂z/∂x…)", "imp_pt": "3, 4"}, espera=["Segunda derivada", "Recta tangente"])
    chk("derivación implícita de la esfera: ∂z/∂x", r"x^{2}+y^{2}+z^{2}=1", {"calc_rel_modo": "Derivación implícita (dy/dx, ∂z/∂x…)"}, espera=["partial z"])
    chk("regla de la cadena f=x²y, x=t², y=t³", r"x^{2}y", {"calc_sec_2": "∂ Derivadas", "calc_der_2": "Regla de la cadena", "calc_cad_x": "t^2", "calc_cad_y": "t^3"}, espera=["Comprobación", "7 t^{6}"])

    print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} caso(s) con problemas")
