"""
Batería de pruebas de Mathesis V0.6:
Verifica el motor de Probabilidad (funciones especiales, distribuciones discretas y continuas,
VaR/TVaR, Normal Bivariada, TCL), el motor de Cálculo Actuarial (tablas CNSF/Makeham/De Moivre,
conmutados, identidades A_x + d·ä_x = 1, varianza actuarial, equivalencia exacta entre Reserva
Prospectiva y Retrospectiva y ecuación recursiva de Fackler), la operación IPC compuesta
analisis_completo_1d, el respaldo/restauración JSON seguro sin eval y la ejecución UI completa
de pages/10_Probabilidad.py y pages/11_Calculo_Actuarial.py.
"""
import math
import os
import runpy
import sys

_AQUI = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_AQUI, ".."))
for _p in (_AQUI, _REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fake_streamlit as F
sys.modules.setdefault("streamlit", F.FakeSt({}))

import matplotlib
matplotlib.use("Agg")
import numpy as np
import sympy as sp

import actuarial_motor as AM
import calculo_motor as CM
import probabilidad_motor as PM
from utils import exportar_inventario_json, importar_inventario_json


if __name__ == "__main__":
    malos = 0

    def chk(nombre: str, cond: bool, extra: str = "") -> None:
        global malos
        if not cond:
            malos += 1
        print(("✓ " if cond else "✗ ") + nombre + ("" if cond else f"  [{extra}]"), flush=True)

    # 1. Funciones especiales de probabilidad (sin SciPy)
    chk(
        "inversa Normal Φ(Φ⁻¹(p)) == p con precisión < 1e-12",
        all(abs(PM.Phi_normal(PM.inv_Phi_normal(p)) - p) < 1e-12 for p in (0.001, 0.025, 0.5, 0.95, 0.999)),
    )
    chk(
        "Gamma regularizada P(1, x) == 1 - e^{-x}",
        all(abs(PM.gamma_reg_p(1.0, xv) - (1.0 - math.exp(-xv))) < 1e-12 for xv in (0.2, 1.0, 3.5, 8.0)),
    )
    chk(
        "Beta regularizada I_x(1,1) == x e I_{0.5}(3,3) == 0.5",
        abs(PM.beta_reg_i(0.37, 1.0, 1.0) - 0.37) < 1e-12 and abs(PM.beta_reg_i(0.5, 3.0, 3.0) - 0.5) < 1e-12,
    )

    # 2. Distribuciones discretas: normalización y momentos exactos
    casos_disc = [
        ("Bernoulli", {"p": 0.35}, range(0, 2)),
        ("Binomial", {"n": 25, "p": 0.42}, range(0, 26)),
        ("Geométrica", {"p": 0.30, "convencion": "ensayos"}, range(1, 200)),
        ("Geométrica", {"p": 0.30, "convencion": "fracasos"}, range(0, 200)),
        ("Binomial Negativa", {"r": 4, "p": 0.40}, range(0, 250)),
        ("Hipergeométrica", {"N": 40, "K": 12, "n": 9}, range(0, 10)),
        ("Poisson", {"lam": 4.2}, range(0, 120)),
    ]
    for fam, par, soporte in casos_disc:
        d = PM.evaluar_discreta(fam, par)
        masa = sum(d["pmf"](k) for k in soporte)
        mu_num = sum(k * d["pmf"](k) for k in soporte)
        var_num = sum(((k - d["media"]) ** 2) * d["pmf"](k) for k in soporte)
        chk(
            f"discreta {fam} ({par.get('convencion', '')}): Σp=1, E[X] y Var(X) exactos",
            abs(masa - 1.0) < 1e-9 and abs(mu_num - d["media"]) < 1e-7 and abs(var_num - d["varianza"]) < 1e-6,
            f"masa={masa}, mu={mu_num} vs {d['media']}, var={var_num} vs {d['varianza']}",
        )

    # 3. Distribuciones continuas: inversión de cuantiles y propiedades de VaR / TVaR
    casos_cont = [
        ("Uniforme", {"a": 2.0, "b": 10.0}),
        ("Exponencial", {"lam": 0.5}),
        ("Normal", {"mu": 10.0, "sigma": 2.5}),
        ("Log-Normal", {"mu": 0.8, "sigma": 0.4}),
        ("Gamma", {"alpha": 3.5, "beta": 1.2}),
        ("Weibull", {"k": 2.2, "lam": 4.0}),
        ("Pareto", {"alpha": 3.0, "xm": 100.0}),
        ("Beta", {"alpha": 2.5, "beta": 4.0}),
        ("Ji-Cuadrada (χ²)", {"nu": 6.0}),
        ("t de Student", {"nu": 5.0}),
        ("F de Snedecor", {"d1": 5.0, "d2": 12.0}),
    ]
    for fam_c, par_c in casos_cont:
        dc = PM.evaluar_continua(fam_c, par_c)
        q95 = dc["ppf"](0.95)
        p_rec = dc["cdf"](q95)
        tvar95 = dc["tvar"](0.95)
        chk(
            f"continua {fam_c}: F(VaR_0.95)=0.95 y TVaR_0.95 > VaR_0.95",
            abs(p_rec - 0.95) < 1e-7 and tvar95 > q95,
            f"F(q95)={p_rec}, q95={q95}, tvar95={tvar95}",
        )

    # Propiedades analíticas exactas de cola actuarial
    d_exp = PM.evaluar_continua("Exponencial", {"lam": 0.4})
    chk("pérdida de memoria en Exponencial: TVaR_α − VaR_α == 1/λ", abs((d_exp["tvar"](0.95) - d_exp["ppf"](0.95)) - 2.5) < 1e-9)
    d_par = PM.evaluar_continua("Pareto", {"alpha": 2.5, "xm": 50.0})
    chk("razón de cola pesada en Pareto: TVaR_α / VaR_α == α/(α−1)", abs(d_par["tvar"](0.90) / d_par["ppf"](0.90) - (2.5 / 1.5)) < 1e-9)

    # Normal Bivariada y TCL
    bv = PM.normal_bivariada_info(1.0, 2.0, 2.0, 3.0, 0.6, 3.0)
    chk("Normal Bivariada: E[Y|X=3] = 3.8 y Var(Y|X) = 5.76", abs(bv["mu_cond"] - 3.8) < 1e-12 and abs(bv["var_cond"] - 5.76) < 1e-12)
    tcl_n2 = PM.simular_tcl("Exponencial", n_muestra=2, m_replicas=1200, semilla=7)
    tcl_n60 = PM.simular_tcl("Exponencial", n_muestra=60, m_replicas=1200, semilla=7)
    chk("TCL reduce distancia Kolmogorov-Smirnov al crecer n (n=2 vs n=60)", tcl_n60["ks_dist"] < tcl_n2["ks_dist"] and tcl_n60["ks_dist"] < 0.06)

    # 4. Motor Actuarial: Tablas biométricas, UDD, conmutados e identidades fundamentales
    for mod_m in AM.MODELOS_MORTALIDAD:
        tb = AM.generar_tabla_mortalidad(mod_m, radix=100_000.0, omega=99 if "De Moivre" in mod_m else 105)
        cn = AM.calcular_conmutados(tb, 0.055)
        err_cohorte = abs(float(np.sum(tb["dx"])) - 100_000.0)
        err_udd = float(np.max(np.abs(tb["ex_comp"] - (tb["ex"] + 0.5))))
        err_conm = float(np.max(np.abs(cn["Mx"] + cn["d"] * cn["Nx"] - cn["Dx"])))
        chk(
            f"tabla '{mod_m[:26]}…': Σd_x=l₀, e̊_x=e_x+0.5 y M_x+d·N_x=D_x",
            err_cohorte < 1e-7 and err_udd < 1e-11 and err_conm < 1e-9,
            f"cohorte={err_cohorte}, udd={err_udd}, conm={err_conm}",
        )

    # Verificación exacta cerrada en Ley de De Moivre (ω_dm = 100 => omega=99): en x=30 quedan 70 años uniformes => e̊_30 = 35.0
    tb_dm = AM.generar_tabla_mortalidad("Ley Uniforme de De Moivre (l_x = l₀(1 − x/ω))", omega=99)
    chk("De Moivre (ω=100) en x=30 tiene esperanza completa exacta e̊_30 = 35.0", abs(float(tb_dm["ex_comp"][30]) - 35.0) < 1e-12)

    tb_em = AM.generar_tabla_mortalidad(AM.MODELOS_MORTALIDAD[0], omega=110)
    cn_em = AM.calcular_conmutados(tb_em, 0.055)
    d_act = cn_em["d"]
    ax_35 = AM.valuar_seguro(tb_em, 0.055, "Ordinario de Vida Entera (A_x)", x=35, suma_asegurada=1.0)
    adot_35 = AM.valuar_anualidad(cn_em, x=35, n=None, anticipada=True)["valor_anual"]
    chk("identidad vitalicia A_35 + d·ä_35 == 1 y Var(Z) > 0", abs(ax_35["a1_unitario"] + d_act * adot_35 - 1.0) < 1e-12 and ax_35["var_unitaria"] > 0)

    a_temp = AM.valuar_seguro(tb_em, 0.055, "Temporal a n años (A¹_{x:n|})", x=35, n=20, suma_asegurada=1.0)["a1_unitario"]
    a_dpuro = AM.valuar_seguro(tb_em, 0.055, "Dotal Puro a n años (_nE_x)", x=35, n=20, suma_asegurada=1.0)["a1_unitario"]
    a_dmix = AM.valuar_seguro(tb_em, 0.055, "Dotal Mixto a n años (A_{x:n|})", x=35, n=20, suma_asegurada=1.0)["a1_unitario"]
    adot_35_20 = AM.valuar_anualidad(cn_em, x=35, n=20, anticipada=True)["valor_anual"]
    chk("descomposición dotal A¹_{35:20|} + _20E_35 == A_{35:20|} y A + d·ä == 1", abs((a_temp + a_dpuro) - a_dmix) < 1e-13 and abs(a_dmix + d_act * adot_35_20 - 1.0) < 1e-12)

    # 5. Equivalencia exacta entre Reserva Prospectiva y Retrospectiva + Ecuación Recursiva de Fackler
    planes_prueba = [
        ("Ordinario de Vida Entera", 40, 71, 71, 100_000.0),
        ("Ordinario de Vida Entera", 40, 71, 15, 100_000.0),  # Pagos limitados h=15 < ω+1-x
        ("Temporal a n años", 35, 20, 20, 250_000.0),
        ("Dotal Mixto a n años", 35, 20, 10, 250_000.0),       # Dotal 20 años con pagos limitados a 10 años
        ("Dotal Puro a n años", 30, 15, 15, 100_000.0),
    ]
    for plan_n, x0, n_c, h_p, sa_v in planes_prueba:
        rv = AM.tabla_reservas(tb_em, 0.055, tipo_plan=plan_n, x=x0, n_cobertura=n_c, h_pagos=h_p, suma_asegurada=sa_v)
        fs = rv["filas"]
        v0_ok = abs(fs[0]["reserva_pros"]) < 1e-7 and abs(fs[0]["reserva_retro"]) < 1e-7
        fin_esp = 0.0 if plan_n.startswith("Temporal") else sa_v
        vn_ok = abs(fs[-1]["reserva_pros"] - fin_esp) < 1e-6
        # Comprobar ecuación recursiva de Fackler en todo t: (_tV + P_t)*(1+i) == q_{x+t}*Benef_muerte + p_{x+t}*_{t+1}V
        fackler_ok = True
        benef_m = 0.0 if plan_n.startswith("Dotal Puro") else sa_v
        for t_idx in range(rv["horizonte"]):
            vt = fs[t_idx]["reserva_pros"]
            vt1 = fs[t_idx + 1]["reserva_pros"]
            pt = fs[t_idx]["prima_t"]
            qxt = float(tb_em["qx"][x0 + t_idx]) if (x0 + t_idx) <= tb_em["omega"] else 1.0
            lhs_f = (vt + pt) * 1.055
            rhs_f = qxt * benef_m + (1.0 - qxt) * vt1
            if abs(lhs_f - rhs_f) > 1e-5:
                fackler_ok = False
                break
        chk(
            f"reservas '{plan_n}' (h={h_p}): Pros≡Retro, _0V=0, _nV exacto y Fackler OK",
            rv["max_dif_pros_retro"] < 1e-6 and v0_ok and vn_ok and fackler_ok,
            f"max_dif={rv['max_dif_pros_retro']}, v0={fs[0]['reserva_pros']}, vn={fs[-1]['reserva_pros']}, fackler={fackler_ok}",
        )

    # 6. Operación compuesta IPC analisis_completo_1d y exportación/importación JSON segura
    x_s = sp.Symbol("x", real=True)
    r_1d = CM.analisis_completo_1d(x_s ** 3 - 3 * x_s, x_s)
    partes_1d = r_1d["datos"].get("partes", {})
    chk(
        "analisis_completo_1d devuelve las 7 subsecciones completas en una llamada",
        set(partes_1d.keys()) == {"dominio", "ceros_cortes", "simetria_periodo", "continuidad_1d", "asintotas", "monotonia_extremos", "concavidad"},
    )

    est_orig = {
        "mis_matrices": {"A_1": sp.Matrix([[1, sp.Symbol("k")], [0, 2]])},
        "mis_vectores": {"V_1": sp.Matrix([3, -4, sp.I])},
        "mis_transformaciones": {
            "T1": {
                "dim_V": 2,
                "dim_W": 2,
                "espacio_V": r"\mathbb{R}^{2}",
                "espacio_W": r"\mathbb{R}^{2}",
                "variables": [sp.Symbol("x_1"), sp.Symbol("x_2")],
                "matriz_asociada": sp.Matrix([[2, 1], [0, 3]]),
                "regla": sp.Matrix([[2 * sp.Symbol("x_1") + sp.Symbol("x_2")], [3 * sp.Symbol("x_2")]]),
                "base_dominio": sp.eye(2),
                "base_codominio": sp.eye(2),
            }
        },
        "mis_complejos": {"Z1": 3 + 4 * sp.I},
        "mis_inversiones": {"BONO_A": {"tea": 0.0825, "plazo": 5.0, "moneda": "MXN"}},
    }
    blob_json = exportar_inventario_json(est_orig)
    est_dest: dict = {}
    resumen_j = importar_inventario_json(blob_json, est_dest)
    chk(
        "roundtrip JSON seguro restaura matrices, vectores, T.L., complejos e inversiones",
        resumen_j == {"matrices": 1, "vectores": 1, "transformaciones": 1, "complejos": 1, "inversiones": 1}
        and est_dest["mis_matrices"]["A_1"] == est_orig["mis_matrices"]["A_1"]
        and est_dest["mis_complejos"]["Z1"] == 3 + 4 * sp.I
        and abs(est_dest["mis_inversiones"]["BONO_A"]["tea"] - 0.0825) < 1e-12,
    )

    bloquea_malicioso = False
    try:
        importar_inventario_json('{"formato":"mathesis_inventario_v1","mis_complejos":{"Z":"__import__(\'os\').system(\'echo\')"}}', {})
    except Exception:
        bloquea_malicioso = True
    chk("importar_inventario_json bloquea inyección de código en JSON", bloquea_malicioso)

    # 7. Ejecución integral de pages/10_Probabilidad.py y pages/11_Calculo_Actuarial.py con FakeSt
    import estilos, teclado_matematico as TM, utils
    orig_kb = TM.teclado_matematico
    TM.teclado_matematico = lambda key, **kw: kw.get("valor_inicial", "") or ""
    try:
        for rel_p in (os.path.join("pages", "10_Probabilidad.py"), os.path.join("pages", "11_Calculo_Actuarial.py")):
            st_sim = F.FakeSt({})
            sys.modules["streamlit"] = st_sim
            estilos.st = st_sim
            utils.st = st_sim
            try:
                runpy.run_path(os.path.join(_REPO, rel_p), run_name="pagina_v06")
                ok_p, err_p = True, ""
            except F.Stop:
                ok_p, err_p = True, ""
            except Exception as exc:
                import traceback
                ok_p, err_p = False, f"{type(exc).__name__}: {exc} | {traceback.format_exc()[-300:]}"
            min_figs = 6 if "11_" in rel_p else 5
            chk(f"ejecución integral de {rel_p} sin errores (figs={st_sim.figs})", ok_p and st_sim.figs >= min_figs and not any(k == "error" for k, _ in st_sim.log), err_p)
    finally:
        TM.teclado_matematico = orig_kb

    # 8. Arquitectura modular V1.0 (nucleo/ y ui/), Recursión de Panjer, Stop-Loss y Ruina de Lundberg
    from nucleo.persistencia import construir_reporte_markdown
    from nucleo.seguridad import parse_seguro as parse_nucleo
    from ui.constructores_lineal import widget_exportar_reporte as widget_ui

    chk("paquetes nucleo/ y ui/ exportan API limpia y retrocompatible", callable(parse_nucleo) and callable(widget_ui))
    doc_md = construir_reporte_markdown("Prueba V1", [("Sección 1", ["Resultado $x=1$"])])
    chk("construir_reporte_markdown genera encabezado académico y secciones", "# Prueba V1" in doc_md and "## Sección 1" in doc_md)

    f_sev = [0.0, 0.5, 0.3, 0.2]  # E[X] = 1.7, E[X²] = 0.5 + 1.2 + 1.8 = 3.5 => Var(X) = 0.61
    for fam_p, par_p in (
        ("Poisson", {"lam": 3.5}),
        ("Binomial", {"m": 12, "q": 0.25}),
        ("Binomial Negativa", {"r": 4.0, "p": 0.5}),
    ):
        rp = AM.recursion_panjer(fam_p, par_p, f_sev, s_max=180)
        masa_p = float(np.sum(rp["pmf"]))
        es_num = float(np.sum(rp["s"] * rp["pmf"]))
        vars_num = float(np.sum(((rp["s"] - es_num) ** 2) * rp["pmf"]))
        chk(
            f"Panjer {fam_p}: Σg_s=1 e identidades de Wald E[S] y Blackwell-Girshick Var(S)",
            abs(masa_p - 1.0) < 1e-8 and abs(es_num - rp["es_teo"]) < 1e-6 and abs(vars_num - rp["vars_teo"]) < 1e-5,
            f"masa={masa_p}, E={es_num} vs {rp['es_teo']}, Var={vars_num} vs {rp['vars_teo']}",
        )

    rp_poi = AM.recursion_panjer("Poisson", {"lam": 4.0}, f_sev, s_max=180)
    sl_0 = AM.prima_stoploss_panjer(rp_poi, retencion_d=0)
    sl_capa = AM.prima_stoploss_panjer(rp_poi, retencion_d=6, limite_capa=8)
    chk(
        "Stop-Loss exacto: π_SL(0)==E[S] y E[S_ced] + E[S_ret] == E[S]",
        abs(sl_0["prima_pura_cedida"] - rp_poi["es_teo"]) < 1e-10
        and abs((sl_capa["prima_pura_cedida"] + sl_capa["esperanza_retenida"]) - rp_poi["es_teo"]) < 1e-10,
    )

    ru_exp = AM.ruina_cramer_lundberg("Exponencial", recargo_theta=0.25, capital_u=10.0, media_exp=2.0)
    # beta = 0.5, R = (0.25 * 0.5)/1.25 = 0.1, psi(10) = (1/1.25)*exp(-1) = 0.8 * e^{-1}
    chk(
        "Cramér-Lundberg Exponencial coincide con fórmula cerrada R=θβ/(1+θ) y ψ(u)",
        abs(ru_exp["R"] - 0.1) < 1e-12 and abs(ru_exp["psi_exacta"] - 0.8 * math.exp(-1.0)) < 1e-12,
    )
    ru_disc = AM.ruina_cramer_lundberg("Discreta", recargo_theta=0.30, capital_u=8.0, probs_sev=f_sev)
    R_d = ru_disc["R"]
    mgf_d = sum(p_j * math.exp(R_d * j) for j, p_j in enumerate(f_sev))
    chk(
        "Cramér-Lundberg Discreta satisface ecuación M_X(R) = 1 + (1+θ)μ_X R",
        R_d > 0 and abs(mgf_d - (1.0 + 1.30 * 1.7 * R_d)) < 1e-8,
    )

    print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
    sys.exit(1 if malos else 0)
