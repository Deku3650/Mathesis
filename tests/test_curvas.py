import time, sympy as sp
import calculo_motor as M
from interprete_latex import latex_a_sympy as LS
S = sp.Integer; R = sp.Rational; malos = 0
t = sp.Symbol("t", real=True)
def txt(r): return " ".join(str(b[1]) if b[0] != "tabla" else " ".join(" ".join(f) for f in b[2]) for b in r["bloques"]).replace("**", "")
def caso(titulo, lat, t0=None, espera=(), datos=None, prohibe=()):
    global malos
    t_ini = time.time()
    try:
        C = LS(lat); r = M.OPERACIONES["analizar_curva"](C, t0)
        T = txt(r); errs = [b[1] for b in r["bloques"] if b[0] == "error"]
        faltan = [e for e in espera if e.lower() not in T.lower()]; sobran = [e for e in prohibe if e.lower() in T.lower()]
        mal = {}
        for k, v in (datos or {}).items():
            g = r["datos"].get(k)
            try:
                if isinstance(v, (list, tuple)): ok_ = g is not None and all(sp.simplify(sp.sympify(a) - sp.sympify(b)) == 0 for a, b in zip(g, v)) and len(g) == len(v)
                elif isinstance(v, bool): ok_ = (g == v)
                else: ok_ = g is not None and sp.simplify(sp.sympify(g) - sp.sympify(v)) == 0
            except Exception: ok_ = False
            if not ok_: mal[k] = (g, v)
        ok = not errs and not faltan and not sobran and not mal
        info = "" if ok else f"  FALTA {faltan} SOBRAN {sobran} ERR {errs} MAL {mal}"
    except Exception as e:
        import traceback; ok, info = False, f"  EXC {type(e).__name__}: {str(e)[:160]}"
    malos += (not ok); print(("✓ " if ok else "✗ ") + f"{titulo:66}({time.time()-t_ini:.2f}s)" + info)
print("══ CIRCUNFERENCIA, HÉLICE")
caso("circunferencia radio 2: suave, κ=1/2, L=4π, circunferencia", r"\langle2\cos t,2\sin t\rangle,\ 0\le t\le 2\pi", None, ["suave", "cerrada", "circunferencia"],
     {"suave": True, "kappa": R(1, 2), "longitud": 4*sp.pi, "rho": S(2)})
caso("circunferencia en t0=π/4: centro (0,0), ρ=2", r"\langle2\cos t,2\sin t\rangle,\ 0\le t\le 2\pi", sp.pi/4, ["Circunferencia osculadora", "izquierda"],
     {"centro0": [0, 0], "rho0": 2, "kappa0": R(1, 2)})
caso("hélice: κ=τ=1/2, hélice circular, L(0..4π)=4√2π", r"\langle\cos t,\sin t,t\rangle,\ 0\le t\le 4\pi", None, ["hélice circular", "Frenet", "longitud de arco"],
     {"kappa": R(1, 2), "tau": R(1, 2), "longitud": 4*sp.sqrt(2)*sp.pi})
caso("hélice t0=0: B=(0,-1,1)/√2, plano osculador", r"\langle\cos t,\sin t,t\rangle,\ 0\le t\le 4\pi", S(0), ["Planos del triedro", "Osculador", "Rectificante", "Normal"],
     {"B0": [0, -1/sp.sqrt(2), 1/sp.sqrt(2)], "T0": [0, 1/sp.sqrt(2), 1/sp.sqrt(2)], "N0": [-1, 0, 0], "tau0": R(1, 2)})
caso("hélice: reparametrización por longitud de arco", r"\langle\cos t,\sin t,t\rangle,\ 0\le t\le 4\pi", None, ["reparametrizar", "longitud de arco"])
print("\n══ CURVAS PLANAS")
caso("parábola t0=0: κ=2, ρ=1/2, centro (0,1/2)", r"\langle t,t^{2}\rangle,\ -2\le t\le 2", S(0), ["Circunferencia osculadora", "Evoluta"],
     {"kappa0": S(2), "rho0": R(1, 2), "centro0": [0, R(1, 2)]})
caso("parábola: κ(t)=2/(1+4t²)^{3/2} y evoluta (−4t³, 3t²+1/2)", r"\langle t,t^{2}\rangle,\ -2\le t\le 2", None, [],
     {"kappa": 2/(1+4*t**2)**R(3, 2), "evoluta": [-4*t**3, 3*t**2 + R(1, 2)]})
caso("elipse ⟨2cos t, sin t⟩ en t0=0: κ=2, ρ=1/2", r"\langle2\cos t,\sin t\rangle,\ 0\le t\le 2\pi", S(0), ["cerrada"], {"kappa0": S(2), "rho0": R(1, 2), "centro0": [R(3, 2), 0]})
caso("espiral logarítmica: κ = 1/(√2 eᵗ)", r"\langle e^{t}\cos t,e^{t}\sin t\rangle,\ 0\le t\le 2\pi", None, [], {"kappa": 1/(sp.sqrt(2)*sp.exp(t))})
caso("curva con signo: antihoraria κ>0", r"\langle\cos t,\sin t\rangle,\ 0\le t\le 2\pi", None, [], {"kappa_signo": S(1)})
caso("sentido horario: κ con signo negativo", r"\langle\cos t,-\sin t\rangle,\ 0\le t\le 2\pi", S(1), ["derecha"], {"kappa_signo": S(-1)})
print("\n══ SUAVIDAD (cúspides y esquinas)")
caso("⟨t²,t³⟩: NO suave en t=0 (cúspide)", r"\langle t^{2},t^{3}\rangle,\ -1\le t\le 1", None, ["NO es suave", "cúspide"], {"suave": False})
caso("cicloide: no suave en t=0, 2π, 4π", r"\langle t-\sin t,1-\cos t\rangle,\ 0\le t\le 4\pi", None, ["NO es suave", "suave a trozos"], {"suave": False})
caso("⟨t,|t|⟩: no diferenciable en 0", r"\langle t,\left|t\right|\rangle,\ -1\le t\le 1", None, ["no es continua"], {"suave": False})
caso("⟨t³,t⟩: suave (r' = (3t²,1) nunca es 0)", r"\langle t^{3},t\rangle,\ -1\le t\le 1", None, ["La curva es suave"], {"suave": True})
caso("en t0=0 de ⟨t²,t³⟩: punto singular, sin tangente", r"\langle t^{2},t^{3}\rangle,\ -1\le t\le 1", S(0), ["punto singular", "No hay vector tangente"])
print("\n══ ESPACIALES")
caso("cúbica alabeada t0=0: κ=2, τ=3, plano osculador z=0", r"\langle t,t^{2},t^{3}\rangle,\ -1\le t\le 1", S(0), ["Planos del triedro"],
     {"kappa0": S(2), "tau0": S(3), "B0": [0, 0, 1], "T0": [1, 0, 0], "N0": [0, 1, 0], "centro0": [0, R(1, 2), 0]})
caso("recta ⟨t,2t,3t⟩: κ=0, es una recta", r"\langle t,2t,3t\rangle,\ 0\le t\le 1", S(0), ["recta", "No hay vector normal"], {"kappa": 0})
caso("circunferencia en el espacio ⟨cos t, sin t, 1⟩: curva plana (τ=0)", r"\langle\cos t,\sin t,1\rangle,\ 0\le t\le 2\pi", None, ["circunferencia"], {"kappa": S(1)})
caso("curva plana inclinada ⟨t,t²,2t²⟩: torsión 0", r"\langle t,t^{2},2t^{2}\rangle,\ 0\le t\le 1", None, ["curva plana"], {"tau": S(0)})
caso("param con otro nombre: r(u)=⟨u,u²,u³⟩", r"r\left(u\right)=\langle u,u^{2},u^{3}\rangle,\ 0\le u\le 1", None, [])
caso("curva de ℝ⁴: κ y longitud", r"\langle\cos t,\sin t,\cos2t,\sin2t\rangle,\ 0\le t\le \pi", None, ["Curvatura", "Longitud de arco"])
caso("sin intervalo: pide intervalo para la longitud", r"\langle\cos t,\sin t,t\rangle", None, ["No hay un intervalo finito"])
print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
