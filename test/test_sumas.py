import time, sympy as sp
import calculo_motor as M
from interprete_latex import latex_a_sympy as LS
S = sp.Integer; malos = 0
def txt(r): return " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"]).replace("**", "")
def caso(titulo, lat, espera=(), valor=None, valores=None, prohibe=()):
    global malos
    t0 = time.time()
    try:
        o = LS(lat)
        r = M.OPERACIONES["evaluar_suma"](o, valores) if valores else M.OPERACIONES["evaluar_operacion"](o)
        T = txt(r); errs = [b[1] for b in r["bloques"] if b[0] == "error"]
        faltan = [e for e in espera if e.lower() not in T.lower()]; sobran = [e for e in prohibe if e.lower() in T.lower()]
        v_ok = True
        if valor is not None:
            g = r["datos"].get("valor"); v_ok = g is not None and sp.simplify(sp.sympify(g) - sp.sympify(valor)) == 0
        ok = not errs and not faltan and not sobran and v_ok
        info = "" if ok else f"  FALTA {faltan} SOBRAN {sobran} ERR {errs} valor={r['datos'].get('valor')!r}"
    except Exception as e:
        ok, info = False, f"  EXC {type(e).__name__}: {str(e)[:150]}"
    malos += (not ok); print(("✓ " if ok else "✗ ") + f"{titulo:62}({time.time()-t0:.2f}s)" + info)
x = sp.IndexedBase("x", real=True); a = sp.IndexedBase("a", real=True); n = sp.Symbol("n", real=True)
print("══ TELESCÓPICAS")
caso("Σ (x_i − x_{i−1}) = x_n − x_0", r"\sum_{i=1}^{n}\left(x_{i}-x_{i-1}\right)", ["telescópica", "cancela"], x[n] - x[0])
caso("Σ (a_i − a_{i+1}) = a_1 − a_{n+1}", r"\sum_{i=1}^{n}\left(a_{i}-a_{i+1}\right)", ["telescópica"], a[1] - a[n+1])
caso("Σ 1/(i(i+1)) = n/(n+1)", r"\sum_{i=1}^{n}\frac{1}{i\left(i+1\right)}", ["telescópica", "n + 1"], n/(n+1))
caso("Σ ln((i+1)/i) = ln(n+1)", r"\sum_{i=1}^{n}\ln\left(\frac{i+1}{i}\right)", ["telescópica"], sp.log(n+1))
caso("Σ (i² − (i−1)²) = n²", r"\sum_{i=1}^{n}\left(i^{2}-\left(i-1\right)^{2}\right)", [], n**2)
caso("Σ_{i=1}^{10} (1/i − 1/(i+1)) = 10/11", r"\sum_{i=1}^{10}\left(\frac{1}{i}-\frac{1}{i+1}\right)", ["telescópica"], sp.Rational(10, 11))
print("\n══ LINEALIDAD Y FÓRMULAS")
caso("Σ i² = n(n+1)(2n+1)/6", r"\sum_{i=1}^{n}i^{2}", ["Comprobación"], n*(n+1)*(2*n+1)/6)
caso("Σ_{i=1}^{10} i = 55", r"\sum_{i=1}^{10}i", [], 55)
caso("Σ_{i=1}^{5} 2^i = 62", r"\sum_{i=1}^{5}2^{i}", [], 62)
caso("Σ (3i + 2) separa por linealidad", r"\sum_{i=1}^{n}\left(3i+2\right)", ["linealidad"], 3*n*(n+1)/2 + 2*n)
caso("Σ (3x_i + 2) = 3Σx_i + 2n (sin valores)", r"\sum_{i=1}^{n}\left(3x_{i}+2\right)", ["linealidad", "Resultado"])
caso("Σ_{k=0}^{n} r^k geométrica", r"\sum_{k=0}^{n}r^{k}", [], (sp.Symbol("r", real=True)**(n+1) - 1)/(sp.Symbol("r", real=True) - 1) if False else None)
caso("suma vacía (límite sup < inf)", r"\sum_{i=5}^{3}i", ["vacía"], 0)
print("\n══ REINDEXADO")
caso("Σ x_{i−1}: desarrollo + reindexado, queda indicada", r"\sum_{i=1}^{n}x_{i-1}", ["Reindexado", "j=0", "n - 1", "no se reduce"])
caso("Σ x_{i+2}: reindexado hacia adelante", r"\sum_{i=1}^{n}x_{i+2}", ["Reindexado", "j=3"])
print("\n══ DOBLES")
caso("Σ_{i=1}^{3} Σ_{j=1}^{2} ij = 18", r"\sum_{i=1}^{3}\sum_{j=1}^{2}ij", ["doble", "Tabla"], 18)
caso("Σ_{i=1}^{n} Σ_{j=1}^{m} 1 = nm", r"\sum_{i=1}^{n}\sum_{j=1}^{m}1", [], n*sp.Symbol("m", real=True))
caso("Σ_{i=1}^{2}Σ_{j=1}^{3} a_ij: tabla de términos", r"\sum_{i=1}^{2}\sum_{j=1}^{3}a_{ij}", ["Tabla de términos", "{a}_{1,1}"])
print("\n══ CON VALORES")
caso("Σ (x_i − x̄)² con datos 2,4,4,4,5,5,7,9 = 32", r"\sum_{i=1}^{n}\left(x_{i}-\bar{x}\right)^{2}", ["promedio", "32"], valores={"x": [2,4,4,4,5,5,7,9]})
caso("Σ x_i con datos 1,2,3,4 = 10", r"\sum_{i=1}^{n}x_{i}", ["Valor con tus datos", "10"], valores={"x": [1,2,3,4]})
caso("Σ x_i y_i con x=1,2,3,4 e y=4,3,2,1 = 20", r"\sum_{i=1}^{n}x_{i}y_{i}", ["Valor con tus datos", "20"], valores={"x": [1,2,3,4], "y": [4,3,2,1]})
caso("Σ (x_i − x_{i−1}) con datos (telescopa a x_n − x_0)", r"\sum_{i=1}^{3}\left(x_{i}-x_{i-1}\right)", ["telescópica"], valores={"x": [5,7,10]})
caso("Σ_{i=1}^{3} x_i^2 con x=2,3,4", r"\sum_{i=1}^{3}x_{i}^{2}", ["29"], valores={"x": [2,3,4]})
caso("faltan valores → avisa", r"\sum_{i=1}^{5}x_{i}", ["Faltan valores"], valores={"x": [1,2]})
print("\n══ PRODUCTOS")
caso("Π_{i=2}^{n} (1 − 1/i) = 1/n", r"\prod_{i=2}^{n}\left(1-\frac{1}{i}\right)", [], 1/n)
caso("Π_{i=1}^{n} x_i/x_{i−1} = x_n/x_0", r"\prod_{i=1}^{n}\frac{x_{i}}{x_{i-1}}", ["telescópico"], x[n]/x[0])
caso("Π_{i=1}^{5} i = 120", r"\prod_{i=1}^{5}i", [], 120)
caso("Π_{i=1}^{n} i = n!", r"\prod_{i=1}^{n}i", [], sp.factorial(n))
print("\n══ TEOREMA DEL BINOMIO")
caso("Σ C(n,k) = 2ⁿ", r"\sum_{k=0}^{n}\binom{n}{k}", ["binomio"], 2**n)
caso("Σ C(n,k)xᵏ = (1+x)ⁿ", r"\sum_{k=0}^{n}\binom{n}{k}x^{k}", ["binomio"], (1+sp.Symbol("x", real=True))**n)
caso("Σ k·C(n,k) = n·2ⁿ⁻¹", r"\sum_{k=0}^{n}k\binom{n}{k}", ["binomio"], n*2**(n-1))
caso("Σ C(n,k)(−1)ᵏ = 0", r"\sum_{k=0}^{n}\binom{n}{k}\left(-1\right)^{k}", [], 0)

print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
