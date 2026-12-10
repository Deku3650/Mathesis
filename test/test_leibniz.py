import sympy as sp
from interprete_latex import latex_a_sympy as LS, ErrorLatex, leer_en_espanol as L
x, y = sp.symbols("x y", real=True); malos = 0
def chk(n, c, extra=""):
    global malos; malos += (not c); print(("✓ " if c else "✗ ") + n + ("" if c else f"   {extra}"))
for lat, esp in [(r"\frac{d\left(x^{2}\right)}{dx}", sp.Derivative(x**2, x)), (r"\frac{dx^{2}}{dx}", sp.Derivative(x**2, x)), (r"\frac{d^{2}\left(x^{3}\right)}{dx^{2}}", sp.Derivative(x**3, (x, 2))),
                 (r"\frac{\partial\left(x^{2}y\right)}{\partial x}", sp.Derivative(x**2*y, x)), (r"\frac{\partial^{2}\left(x^{3}y^{2}\right)}{\partial x\partial y}", sp.Derivative(x**3*y**2, x, y)),
                 (r"\partial_{x}\left(x^{2}y\right)", sp.Derivative(x**2*y, x)), (r"\partial_{xy}\left(x^{2}y^{3}\right)", sp.Derivative(x**2*y**3, x, y))]:
    chk(f"derivada Leibniz {lat[:50]}", LS(lat) == esp, str(LS(lat)))
for lat in [r"\frac{dy}{dx}", r"\frac{d^{2}y}{dx^{2}}", r"\frac{\partial f}{\partial x}", r"\frac{dx}{dt}"]:
    try: LS(lat); chk(f"debe AVISAR (no resultado falso): {lat}", False, "no avisó")
    except ErrorLatex as e: chk(f"avisa en vez de inventar: {lat}", "solo una letra" in str(e))
for lat, esp in [(r"\frac{a}{b}", sp.Symbol("a", real=True)/sp.Symbol("b", real=True)), (r"\frac{d}{2}", sp.Symbol("d", real=True)/2), (r"\frac{1}{x}", 1/x)]:
    chk(f"fracción normal intacta {lat}", LS(lat) == esp)
for lat in [r"\lim_{\left(x,y\right)\to\left(0,0\right)}\frac{xy}{x^{2}+y^{2}}", r"\lim_{x,y\to0}\frac{xy}{x^{2}+y^{2}}", r"\lim_{(x,y)\to(1,2)}\left(x+y\right)"]:
    chk(f"límite en ℝ² {lat[:55]}", type(LS(lat)).__name__ == "LimiteMulti")
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
