# pages/10_Probabilidad.py
import math

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
import sympy as sp
from matplotlib.ticker import AutoMinorLocator

# 1. CONFIGURACIÓN DE PÁGINA (SIEMPRE PRIMERO)
st.set_page_config(
    page_title="Probabilidad y Distribuciones - MATHESIS",
    page_icon="🎲",
    layout="wide",
)

from estilos import cargar_estilos_globales, encabezado_pagina, header_tarjeta, subheader_tarjeta  # noqa: E402
from probabilidad_motor import (  # noqa: E402
    densidad_normal_bivariada,
    evaluar_continua,
    evaluar_discreta,
    normal_bivariada_info,
    phi_normal,
    simular_tcl,
)
from utils import (  # noqa: E402
    calcular_con_limite,
    imprimir_matriz_simbolica,
    inicializar_estado,
    latex_identificador,
    leer_expresion_st,
    mostrar_figura_segura,
    widget_exportar_reporte,
)

try:
    from interprete_latex import ErrorLatex, ErrorNoSoportado, latex_a_sympy
    from teclado_matematico import teclado_matematico
    _TIENE_TECLADO = True
except Exception:
    _TIENE_TECLADO = False

cargar_estilos_globales()
inicializar_estado()

AZUL = "#0369a1"
NARANJA = "#ea580c"
VERDE = "#15803d"
ROJO = "#dc2626"
MORADO = "#7c3aed"
OSCURO = "#1e293b"
CLARO = "#cbd5e1"
FONDO = "#ffffff"


def _fmt_num(v: float, dec: int = 4) -> str:
    if math.isnan(v):
        return "No existe"
    if math.isinf(v):
        return "+∞" if v > 0 else "−∞"
    return f"{v:,.{dec}f}"


def _lienzo_prob(w=6.8, h=4.5, xlabel="x", ylabel="Densidad / Masa", titulo=""):
    fig, ax = plt.subplots(figsize=(w, h), dpi=110, facecolor=FONDO)
    ax.set_facecolor("#fbfdff")
    ax.minorticks_on()
    ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.grid(True, which="major", color=CLARO, lw=0.9, alpha=0.9)
    ax.grid(True, which="minor", color="#e2e8f0", lw=0.5, alpha=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(OSCURO)
        ax.spines[s].set_linewidth(1.35)
    ax.tick_params(colors=OSCURO, labelsize=8.5)
    ax.set_xlabel(xlabel, color=OSCURO, fontweight="bold", fontsize=9.5)
    ax.set_ylabel(ylabel, color=OSCURO, fontweight="bold", fontsize=9.5)
    if titulo:
        ax.set_title(titulo, color=OSCURO, fontweight="bold", fontsize=10.5, pad=10)
    return fig, ax


# ==============================================================================
# ENCABEZADO PRINCIPAL
# ==============================================================================
encabezado_pagina(
    "🎲 Módulo de Probabilidad, Modelos de Pérdida y Simulación Estocástica",
    "Distribuciones discretas y continuas, medidas de riesgo actuarial (VaR y TVaR), variables simbólicas, vectores normales bivariados y simulación Monte Carlo (LGN y TCL).",
)

tab_disc, tab_cont, tab_simb, tab_biv, tab_mc = st.tabs([
    "🎯 1. Distribuciones Discretas",
    "📈 2. Continuas y Riesgo (VaR / TVaR)",
    "🧮 3. Variable Aleatoria Simbólica",
    "🔗 4. Normal Bivariada y Covarianza",
    "🎲 5. Monte Carlo, LGN y TCL",
])


# ==============================================================================
# PESTAÑA 1: DISTRIBUCIONES DISCRETAS
# ==============================================================================
with tab_disc:
    cd1, cd2 = st.columns([1.05, 1.35], gap="large")
    with cd1:
        with st.container(border=True):
            header_tarjeta("1. Selección y Parámetros de la Ley Discreta")
            fam_d = st.selectbox(
                "Familia de distribución:",
                ["Binomial", "Poisson", "Geométrica", "Binomial Negativa", "Hipergeométrica", "Bernoulli"],
                key="pr_disc_fam",
            )
            params_d: dict = {}
            if fam_d == "Bernoulli":
                params_d["p"] = st.slider("Probabilidad de éxito p:", min_value=0.01, max_value=0.99, value=0.40, step=0.01, key="pr_ber_p")
            elif fam_d == "Binomial":
                p1, p2 = st.columns(2)
                params_d["n"] = int(p1.number_input("Número de ensayos (n):", min_value=1, max_value=250, value=20, step=1, key="pr_bin_n"))
                params_d["p"] = float(p2.slider("Probabilidad de éxito p:", min_value=0.0, max_value=1.0, value=0.35, step=0.01, key="pr_bin_p"))
            elif fam_d == "Geométrica":
                p1, p2 = st.columns(2)
                params_d["p"] = float(p1.slider("Probabilidad de éxito p:", min_value=0.02, max_value=0.99, value=0.25, step=0.01, key="pr_geo_p"))
                conv_lbl = p2.radio("Soporte:", ["Ensayos (k ≥ 1)", "Fracasos (k ≥ 0)"], key="pr_geo_conv")
                params_d["convencion"] = "ensayos" if conv_lbl.startswith("Ensayos") else "fracasos"
            elif fam_d == "Binomial Negativa":
                p1, p2 = st.columns(2)
                params_d["r"] = int(p1.number_input("Éxitos objetivo (r):", min_value=1, max_value=100, value=4, step=1, key="pr_nb_r"))
                params_d["p"] = float(p2.slider("Probabilidad de éxito p:", min_value=0.05, max_value=0.99, value=0.35, step=0.01, key="pr_nb_p"))
            elif fam_d == "Hipergeométrica":
                p1, p2, p3 = st.columns(3)
                N_h = int(p1.number_input("Población total (N):", min_value=2, max_value=500, value=50, step=1, key="pr_hip_N"))
                K_h = int(p2.number_input("Éxitos en población (K):", min_value=0, max_value=N_h, value=min(15, N_h), step=1, key="pr_hip_K"))
                n_h = int(p3.number_input("Tamaño de muestra (n):", min_value=1, max_value=N_h, value=min(10, N_h), step=1, key="pr_hip_n"))
                params_d = {"N": N_h, "K": K_h, "n": n_h}
            else:
                params_d["lam"] = float(st.number_input("Tasa media de ocurrencia λ (> 0):", min_value=0.05, max_value=150.0, value=4.5, step=0.25, key="pr_poi_l"))

            info_d = evaluar_discreta(fam_d, params_d)
            ks_d = info_d["ks"]

            subheader_tarjeta("2. Cálculo Exacto de Probabilidades por Intervalo")
            q1, q2 = st.columns(2)
            a_d = int(q1.number_input("Límite inferior a (entero):", min_value=int(ks_d[0]), max_value=int(ks_d[-1]), value=int(ks_d[0]), step=1, key="pr_disc_a"))
            b_d = int(q2.number_input("Límite superior b (entero):", min_value=int(ks_d[0]), max_value=int(ks_d[-1]), value=int(min(ks_d[-1], max(ks_d[0], round(info_d["media"])))), step=1, key="pr_disc_b"))

            if a_d > b_d:
                st.warning("⚠️ Como a > b, el evento {a ≤ X ≤ b} es vacío y su probabilidad es 0.")
                prob_ab_d = 0.0
            else:
                prob_ab_d = sum(info_d["pmf"](k) for k in range(a_d, b_d + 1))

            prob_eq_b = info_d["pmf"](b_d)
            prob_le_b = info_d["cdf"](b_d)

            st.latex(info_d["formula_ltx"])
            st.latex(info_d["mgf_ltx"])

    with cd2:
        with st.container(border=True):
            header_tarjeta(f"Función de Masa P(X = k) y Acumulada F(k) — {fam_d}")
            pmf_vals = np.array([info_d["pmf"](k) for k in ks_d], dtype=float)
            cdf_vals = np.cumsum(pmf_vals)

            fig_d, (ax_p, ax_c) = plt.subplots(2, 1, figsize=(7.2, 5.6), dpi=110, facecolor=FONDO, sharex=True)
            for ax_i in (ax_p, ax_c):
                ax_i.set_facecolor("#fbfdff")
                ax_i.grid(True, which="major", color=CLARO, lw=0.85, alpha=0.9)
                for s in ("top", "right"):
                    ax_i.spines[s].set_visible(False)

            colores_bar = [NARANJA if (a_d <= k <= b_d) else AZUL for k in ks_d]
            ax_p.bar(ks_d, pmf_vals, width=0.62, color=colores_bar, alpha=0.88, edgecolor=OSCURO, linewidth=0.5)
            ax_p.axvline(info_d["media"], color=ROJO, ls="--", lw=1.6, label=f"E[X] = {info_d['media']:.3f}")
            ax_p.set_ylabel("P(X = k)", fontweight="bold", fontsize=9, color=OSCURO)
            ax_p.set_title(f"Masa de Probabilidad (Evento [{a_d}, {b_d}] sombreado: P = {prob_ab_d:.5f})", fontweight="bold", fontsize=10, color=OSCURO)
            ax_p.legend(loc="upper right", fontsize=8.5)

            ax_c.step(ks_d, np.minimum(1.0, cdf_vals), where="post", color=VERDE, lw=2.3, label="F(k) = P(X ≤ k)")
            ax_c.set_ylim(-0.03, 1.05)
            ax_c.set_xlabel("Valores k del soporte", fontweight="bold", fontsize=9, color=OSCURO)
            ax_c.set_ylabel("F(k)", fontweight="bold", fontsize=9, color=OSCURO)
            ax_c.legend(loc="lower right", fontsize=8.5)
            fig_d.tight_layout()
            mostrar_figura_segura(fig_d)

    with st.container(border=True):
        subheader_tarjeta("Momentos Exactos y Resumen de Probabilidades")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Esperanza E[X]", _fmt_num(info_d["media"]))
        m2.metric("Varianza Var(X)  ·  σ", f"{_fmt_num(info_d['varianza'])}  ·  {_fmt_num(info_d['desv'])}")
        m3.metric(f"P({a_d} ≤ X ≤ {b_d})", f"{prob_ab_d:.6f}")
        m4.metric(f"P(X = {b_d})  |  F({b_d})", f"{prob_eq_b:.5f}  |  {prob_le_b:.5f}")


# ==============================================================================
# PESTAÑA 2: DISTRIBUCIONES CONTINUAS Y MEDIDAS DE RIESGO ACTUARIAL (VaR / TVaR)
# ==============================================================================
with tab_cont:
    cc1, cc2 = st.columns([1.05, 1.35], gap="large")
    with cc1:
        with st.container(border=True):
            header_tarjeta("1. Familia Continua / Modelo de Severidad Actuarial")
            fam_c = st.selectbox(
                "Seleccione la distribución continua:",
                [
                    "Normal",
                    "Exponencial",
                    "Gamma",
                    "Log-Normal",
                    "Weibull",
                    "Pareto",
                    "Beta",
                    "Uniforme",
                    "Ji-Cuadrada (χ²)",
                    "t de Student",
                    "F de Snedecor",
                ],
                key="pr_cont_fam",
            )
            params_c: dict = {}
            if fam_c == "Normal":
                p1, p2 = st.columns(2)
                params_c["mu"] = float(p1.number_input("Media μ:", value=0.0, step=0.5, key="pc_n_mu"))
                params_c["sigma"] = float(p2.number_input("Desviación σ (> 0):", min_value=0.05, value=1.0, step=0.25, key="pc_n_sig"))
            elif fam_c == "Exponencial":
                params_c["lam"] = float(st.number_input("Tasa de riesgo λ (> 0):", min_value=0.02, value=0.5, step=0.1, key="pc_exp_l"))
            elif fam_c == "Gamma":
                p1, p2 = st.columns(2)
                params_c["alpha"] = float(p1.number_input("Forma α (> 0):", min_value=0.1, value=3.0, step=0.5, key="pc_gam_a"))
                params_c["beta"] = float(p2.number_input("Tasa β (> 0):", min_value=0.05, value=1.0, step=0.25, key="pc_gam_b"))
            elif fam_c == "Log-Normal":
                p1, p2 = st.columns(2)
                params_c["mu"] = float(p1.number_input("Parámetro log-escala μ:", value=1.0, step=0.25, key="pc_ln_mu"))
                params_c["sigma"] = float(p2.number_input("Volatilidad logarítmica σ (> 0):", min_value=0.05, max_value=2.5, value=0.5, step=0.05, key="pc_ln_s"))
            elif fam_c == "Weibull":
                p1, p2 = st.columns(2)
                params_c["k"] = float(p1.number_input("Forma k (> 0):", min_value=0.2, value=2.0, step=0.25, key="pc_wei_k"))
                params_c["lam"] = float(p2.number_input("Escala λ (> 0):", min_value=0.1, value=3.0, step=0.5, key="pc_wei_l"))
            elif fam_c == "Pareto":
                p1, p2 = st.columns(2)
                params_c["alpha"] = float(p1.number_input("Índice de cola α (> 0):", min_value=0.5, value=2.5, step=0.25, key="pc_par_a"))
                params_c["xm"] = float(p2.number_input("Umbral mínimo x_m (> 0):", min_value=0.1, value=100.0, step=10.0, key="pc_par_xm"))
            elif fam_c == "Beta":
                p1, p2 = st.columns(2)
                params_c["alpha"] = float(p1.number_input("Parámetro α (> 0):", min_value=0.1, value=2.5, step=0.25, key="pc_bet_a"))
                params_c["beta"] = float(p2.number_input("Parámetro β (> 0):", min_value=0.1, value=4.0, step=0.25, key="pc_bet_b"))
            elif fam_c == "Uniforme":
                p1, p2 = st.columns(2)
                a_u = float(p1.number_input("Extremo inferior a:", value=0.0, step=1.0, key="pc_uni_a"))
                b_u = float(p2.number_input("Extremo superior b (> a):", value=max(a_u + 1.0, 10.0), step=1.0, key="pc_uni_b"))
                if b_u <= a_u:
                    b_u = a_u + 1.0
                params_c = {"a": a_u, "b": b_u}
            elif fam_c == "Ji-Cuadrada (χ²)":
                params_c["nu"] = float(st.number_input("Grados de libertad ν (> 0):", min_value=1.0, max_value=200.0, value=5.0, step=1.0, key="pc_chi_nu"))
            elif fam_c == "t de Student":
                params_c["nu"] = float(st.number_input("Grados de libertad ν (> 0):", min_value=0.5, max_value=200.0, value=4.0, step=0.5, key="pc_t_nu"))
            else:
                p1, p2 = st.columns(2)
                params_c["d1"] = float(p1.number_input("Grados numerador d₁:", min_value=1.0, max_value=200.0, value=5.0, step=1.0, key="pc_f_d1"))
                params_c["d2"] = float(p2.number_input("Grados denominador d₂:", min_value=1.0, max_value=200.0, value=10.0, step=1.0, key="pc_f_d2"))

            info_c = evaluar_continua(fam_c, params_c)
            x_lo_g, x_hi_g = info_c["rango"]

            subheader_tarjeta("2. Probabilidad de Intervalo y Nivel de Confianza de Riesgo")
            ic1, ic2, ic3 = st.columns(3)
            x_a = float(ic1.number_input("Desde a:", value=round(x_lo_g + 0.2 * (x_hi_g - x_lo_g), 3), step=0.25, key=f"pc_xa_{fam_c}"))
            x_b = float(ic2.number_input("Hasta b:", value=round(x_lo_g + 0.7 * (x_hi_g - x_lo_g), 3), step=0.25, key=f"pc_xb_{fam_c}"))
            alpha_var = float(ic3.slider("Nivel α (VaR / TVaR):", min_value=0.50, max_value=0.995, value=0.95, step=0.005, key="pc_alpha"))

            prob_int_c = max(0.0, info_c["cdf"](x_b) - info_c["cdf"](x_a)) if x_b >= x_a else 0.0
            var_val = info_c["ppf"](alpha_var)
            tvar_val = info_c["tvar"](alpha_var)

            st.latex(info_c["formula_ltx"])
            st.latex(info_c["mgf_ltx"])

    with cc2:
        with st.container(border=True):
            header_tarjeta(f"Función de Densidad f(x), Área P(a ≤ X ≤ b) y Cola de Riesgo — {fam_c}")
            x_min_plot = min(x_lo_g, x_a)
            x_max_plot = max(x_hi_g, min(var_val * 1.18 if math.isfinite(var_val) else x_hi_g, x_hi_g * 1.45))
            xs_c = np.linspace(x_min_plot, x_max_plot, 400)
            ys_c = np.array([info_c["pdf"](float(xv)) for xv in xs_c], dtype=float)

            fig_c, ax_f = _lienzo_prob(xlabel="x", ylabel="f(x)", titulo=f"Densidad {fam_c} · P({x_a:g} ≤ X ≤ {x_b:g}) = {prob_int_c:.5f}")
            ax_f.plot(xs_c, ys_c, color=AZUL, lw=2.5, label="Densidad f(x)")

            if x_b > x_a:
                xs_somb = np.linspace(max(x_min_plot, x_a), min(x_max_plot, x_b), 180)
                ys_somb = np.array([info_c["pdf"](float(xv)) for xv in xs_somb], dtype=float)
                ax_f.fill_between(xs_somb, 0.0, ys_somb, color=AZUL, alpha=0.22, label=f"Área [{x_a:g}, {x_b:g}] = {prob_int_c:.4f}")

            if math.isfinite(var_val) and var_val <= x_max_plot:
                xs_cola = np.linspace(var_val, x_max_plot, 140)
                ys_cola = np.array([info_c["pdf"](float(xv)) for xv in xs_cola], dtype=float)
                ax_f.fill_between(xs_cola, 0.0, ys_cola, color=ROJO, alpha=0.25, label=f"Cola 1−α ({(1-alpha_var)*100:.1f}%)")
                ax_f.axvline(var_val, color=ROJO, ls="--", lw=1.8, label=f"VaR_{alpha_var:.3g} = {var_val:.3f}")
            if math.isfinite(tvar_val) and tvar_val <= x_max_plot:
                ax_f.axvline(tvar_val, color=MORADO, ls="-.", lw=1.8, label=f"TVaR_{alpha_var:.3g} = {tvar_val:.3f}")

            ax_f.set_ylim(bottom=0.0)
            ax_f.legend(loc="upper right", fontsize=8.2, framealpha=0.94)
            mostrar_figura_segura(fig_c)

    with st.container(border=True):
        subheader_tarjeta("Momentos y Medidas Actuariales de Riesgo de Cola")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Esperanza E[X]", _fmt_num(info_c["media"]))
        k2.metric("Desviación Estándar σ", _fmt_num(info_c["desv"]))
        k3.metric(f"Value-at-Risk VaR({alpha_var*100:.1f}%)", _fmt_num(var_val))
        k4.metric(f"Tail-VaR / CTE TVaR({alpha_var*100:.1f}%)", _fmt_num(tvar_val))
        st.caption(
            "📌 **Interpretación Actuarial:** $\\operatorname{VaR}_\\alpha(X) = F_X^{-1}(\\alpha)$ es la pérdida máxima con confianza $\\alpha$; "
            "$\\operatorname{TVaR}_\\alpha(X) = \\mathbb{E}[X \\mid X > \\operatorname{VaR}_\\alpha(X)]$ es la severidad esperada cuando se rebasa dicho umbral (medida coherente de riesgo bajo Solvencia II)."
        )


# ==============================================================================
# PESTAÑA 3: VARIABLE ALEATORIA CONTINUA SIMBÓLICA (NORMALIZACIÓN Y MOMENTOS)
# ==============================================================================
with tab_simb:
    with st.container(border=True):
        header_tarjeta("Laboratorio Simbólico: Constante de Normalización c, Momentos y FGM")
        st.caption("Ingresa un núcleo no negativo $g(x)$ en $[a, b]$: Mathesis calcula $c$ tal que $\\int_a^b c\\,g(x)\\,dx = 1$, y deduce $f(x)$, $F(x)$, $\\mathbb{E}[X]$ y $\\operatorname{Var}(X)$.")

        s1, s2 = st.columns([1.4, 1], gap="large")
        x_sym = sp.Symbol("x", real=True)
        g_expr = None

        with s1:
            if _TIENE_TECLADO:
                lat_g = teclado_matematico(
                    "kb_prob_gx",
                    layout="edo",
                    valor_inicial="x\\left(1-x\\right)",
                    placeholder="Escribe g(x) ≥ 0 y pulsa ↵",
                    acoplado=False,
                )
                if lat_g:
                    try:
                        raw_g = latex_a_sympy(lat_g)
                        if isinstance(raw_g, sp.Expr):
                            g_expr = raw_g.subs({s: x_sym for s in raw_g.free_symbols if s.name == "x"})
                        else:
                            st.error("Escribe únicamente la expresión algebraica de g(x).")
                    except (ErrorLatex, ErrorNoSoportado) as e:
                        st.error("No pude interpretar g(x): " + str(e))
            else:
                txt_g = st.text_input("Núcleo de densidad g(x):", value="x*(1 - x)", key="pr_sim_g_txt")
                raw_g = leer_expresion_st(txt_g, solo_reales=True)
                if raw_g is not None:
                    g_expr = raw_g.subs({s: x_sym for s in raw_g.free_symbols if s.name == "x"})

        with s2:
            txt_a = st.text_input("Extremo inferior del soporte a (ej. 0, -1, -oo):", value="0", key="pr_sim_a")
            txt_b = st.text_input("Extremo superior del soporte b (ej. 1, pi, oo):", value="1", key="pr_sim_b")

        if g_expr is not None:
            extra_vars = g_expr.free_symbols - {x_sym}
            if extra_vars:
                st.error("⛔ El núcleo g(x) solo debe depender de x. Variables adicionales: " + ", ".join(map(str, extra_vars)))
            else:
                try:
                    a_lim = -sp.oo if txt_a.strip() in ("-oo", "-inf") else (sp.oo if txt_a.strip() in ("oo", "inf", "+oo") else leer_expresion_st(txt_a, solo_reales=True))
                    b_lim = sp.oo if txt_b.strip() in ("oo", "inf", "+oo") else (-sp.oo if txt_b.strip() in ("-oo", "-inf") else leer_expresion_st(txt_b, solo_reales=True))
                except Exception:
                    a_lim = b_lim = None

                if a_lim is None or b_lim is None or getattr(a_lim, "free_symbols", set()) or getattr(b_lim, "free_symbols", set()):
                    st.error("⛔ Los límites del soporte deben ser constantes reales o ±oo.")
                elif float(sp.N(a_lim)) >= float(sp.N(b_lim)):
                    st.error("⛔ El extremo inferior 'a' debe ser estrictamente menor que 'b'.")
                else:
                    try:
                        # Verificar no negatividad en puntos muestra del soporte
                        a_f = -8.0 if a_lim == -sp.oo else float(sp.N(a_lim))
                        b_f = (a_f + 12.0) if b_lim == sp.oo else float(sp.N(b_lim))
                        if a_lim == -sp.oo and b_lim != sp.oo:
                            a_f = b_f - 12.0
                        xs_chk = np.linspace(a_f + 1e-4 * (b_f - a_f), b_f - 1e-4 * (b_f - a_f), 120)
                        fn_g = sp.lambdify(x_sym, g_expr, "numpy")
                        with np.errstate(all="ignore"):
                            ys_chk = np.broadcast_to(np.asarray(fn_g(xs_chk), dtype=float), xs_chk.shape)
                        if np.any(np.isfinite(ys_chk) & (ys_chk < -1e-9)):
                            st.error("⛔ La función g(x) toma valores negativos en el soporte: no puede definir una densidad de probabilidad.")
                        else:
                            area_g = calcular_con_limite(sp.integrate, args=(g_expr, (x_sym, a_lim, b_lim)), timeout=8)
                            area_s = calcular_con_limite(sp.simplify, args=(area_g,), timeout=6)
                            if area_s.has(sp.Integral) or not getattr(area_s, "is_finite", False) or float(sp.N(area_s)) <= 0:
                                st.error("⛔ La integral ∫ g(x) dx no converge a un número positivo finito en el intervalo indicado.")
                            else:
                                c_norm = sp.simplify(1 / area_s)
                                f_norm = sp.simplify(c_norm * g_expr)
                                ex_sp = calcular_con_limite(sp.integrate, args=(x_sym * f_norm, (x_sym, a_lim, b_lim)), timeout=8)
                                ex2_sp = calcular_con_limite(sp.integrate, args=((x_sym ** 2) * f_norm, (x_sym, a_lim, b_lim)), timeout=8)
                                var_sp = sp.simplify(ex2_sp - ex_sp ** 2)

                                st.divider()
                                st.success(f"✅ Densidad válida con constante de normalización $c = {sp.latex(c_norm)}$.")
                                st.latex(
                                    r"f_X(x) = " + sp.latex(f_norm) + r"\;\cdot\mathbf{1}_{[" + sp.latex(a_lim) + ", " + sp.latex(b_lim) + r"]}(x)"
                                )
                                st.latex(
                                    r"\mathbb{E}[X] = " + sp.latex(sp.simplify(ex_sp))
                                    + r", \qquad \mathbb{E}[X^2] = " + sp.latex(sp.simplify(ex2_sp))
                                    + r", \qquad \operatorname{Var}(X) = " + sp.latex(var_sp)
                                )
                    except TimeoutError:
                        st.warning("⏱️ La integración simbólica excedió el tiempo límite.")
                    except Exception as exc_s:
                        st.error("No fue posible integrar simbólicamente esta densidad: " + str(exc_s))


# ==============================================================================
# PESTAÑA 4: VECTOR ALEATORIO NORMAL BIVARIADO Y MATRIZ DE COVARIANZAS
# ==============================================================================
with tab_biv:
    cb1, cb2 = st.columns([1.05, 1.35], gap="large")
    with cb1:
        with st.container(border=True):
            header_tarjeta("Parámetros del Vector Normal Bivariado (X, Y) ~ N₂(μ, Σ)")
            b1, b2 = st.columns(2)
            mux = float(b1.number_input("Media μ_X:", value=0.0, step=0.5, key="pb_mux"))
            muy = float(b2.number_input("Media μ_Y:", value=0.0, step=0.5, key="pb_muy"))
            b3, b4 = st.columns(2)
            sx = float(b3.number_input("Desviación σ_X (> 0):", min_value=0.1, value=1.5, step=0.25, key="pb_sx"))
            sy = float(b4.number_input("Desviación σ_Y (> 0):", min_value=0.1, value=1.0, step=0.25, key="pb_sy"))
            rho = float(st.slider("Coeficiente de correlación lineal ρ ∈ (−1, 1):", min_value=-0.95, max_value=0.95, value=0.65, step=0.05, key="pb_rho"))
            x0_cond = float(st.number_input("Valor observado X = x₀ (para ley condicional Y | X = x₀):", value=1.0, step=0.5, key="pb_x0"))

            info_bv = normal_bivariada_info(mux, muy, sx, sy, rho, x0_cond)
            Sigma_sp = sp.Matrix([[sp.nsimplify(round(v, 6)) for v in fila] for fila in info_bv["sigma_mat"]])

            st.markdown("**Matriz de Varianzas–Covarianzas $\\Sigma$:**")
            imprimir_matriz_simbolica(Sigma_sp)
            st.latex(
                r"Y \mid (X = " + f"{x0_cond:g}" + r") \;\sim\; \mathcal{N}\!\left("
                + f"{info_bv['mu_cond']:.4f},\\; {info_bv['var_cond']:.4f}" + r"\right)"
            )

            nom_sig = st.text_input("Guardar Σ en el Inventario de Matrices como:", value="SIGMA", key="pb_nom_sig").strip().upper()
            if st.button("💾 Exportar Matriz Σ al Módulo de Matrices", use_container_width=True, key="pb_btn_sig"):
                if nom_sig:
                    st.session_state.mis_matrices[nom_sig] = Sigma_sp
                    st.success(f"Matriz {nom_sig} guardada en memoria compartida ($" + latex_identificador(nom_sig) + "$).")

    with cb2:
        with st.container(border=True):
            header_tarjeta("Elipses de Isodensidad (Mahalanobis) y Recta de Regresión E[Y | X]")
            xg = np.linspace(mux - 3.3 * sx, mux + 3.3 * sx, 160)
            yg = np.linspace(muy - 3.3 * sy, muy + 3.3 * sy, 160)
            Xg, Yg = np.meshgrid(xg, yg)
            Zg = densidad_normal_bivariada(Xg, Yg, mux, muy, sx, sy, rho)

            fig_bv, ax_bv = _lienzo_prob(xlabel="X", ylabel="Y", titulo=f"Contornos de Densidad Conjunta f(x, y) (ρ = {rho:+.2f})")
            cs = ax_bv.contourf(Xg, Yg, Zg, levels=12, cmap="Blues", alpha=0.82)
            ax_bv.contour(Xg, Yg, Zg, levels=6, colors=AZUL, linewidths=1.0)
            fig_bv.colorbar(cs, ax=ax_bv, shrink=0.86, label="f(x, y)")

            ys_reg = info_bv["ordenada_reg"] + info_bv["pendiente_reg"] * xg
            ax_bv.plot(xg, ys_reg, color=ROJO, lw=2.2, label=f"Regresión E[Y|X] = {info_bv['ordenada_reg']:.2f} + ({info_bv['pendiente_reg']:.2f})X")
            ax_bv.axvline(x0_cond, color=VERDE, ls="--", lw=1.5, label=f"Corte X = {x0_cond:g} → E[Y|x₀]={info_bv['mu_cond']:.2f}")
            ax_bv.plot([x0_cond], [info_bv["mu_cond"]], "o", color=NARANJA, ms=8, zorder=7)
            ax_bv.set_ylim(yg[0], yg[-1])
            ax_bv.legend(loc="upper left", fontsize=8.0, framealpha=0.94)
            mostrar_figura_segura(fig_bv)


# ==============================================================================
# PESTAÑA 5: MONTE CARLO, LEY DE LOS GRANDES NÚMEROS Y TEOREMA CENTRAL DEL LÍMITE
# ==============================================================================
with tab_mc:
    with st.container(border=True):
        header_tarjeta("Simulador Estocástico: Ley de los Grandes Números (LGN) y Teorema Central del Límite (TCL)")
        mc1, mc2, mc3, mc4 = st.columns(4)
        pob_mc = mc1.selectbox(
            "Población base (asimétrica / discreta):",
            [
                "Exponencial(λ = 1) — Asimétrica",
                "Pareto(α = 3, x_m = 1) — Cola pesada",
                "Bernoulli(p = 0.25) — Discreta binaria",
                "Poisson(λ = 2) — Conteo",
                "Uniforme(0, 1) — Simétrica acotada",
            ],
            key="mc_pob",
        )
        n_mc = int(mc2.slider("Tamaño muestral por réplica (n):", min_value=2, max_value=250, value=35, step=1, key="mc_n"))
        m_mc = int(mc3.slider("Número de réplicas Monte Carlo (M):", min_value=200, max_value=5000, value=1500, step=100, key="mc_M"))
        sem_mc = int(mc4.number_input("Semilla reproducible:", min_value=1, max_value=999999, value=42, step=1, key="mc_seed"))

        res_mc = simular_tcl(pob_mc, n_mc, m_mc, semilla=sem_mc)

        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Media Teórica μ vs. Empírica", f"{res_mc['mu_teo']:.4f}  |  {res_mc['media_emp']:.4f}")
        r2.metric("Error Estándar σ/√n Teórico", f"{res_mc['se_teo']:.4f}")
        r3.metric("Desviación Empírica de X̄ₙ", f"{res_mc['se_emp']:.4f}")
        r4.metric("Distancia K-S sup|F_M(z) − Φ(z)|", f"{res_mc['ks_dist']:.4f}")

        g1, g2 = st.columns(2, gap="large")
        with g1:
            fig_lgn, ax_l = _lienzo_prob(
                xlabel="Número de observaciones acumuladas (k)",
                ylabel="Promedio acumulado X̄ₖ",
                titulo="Ley Fuerte de los Grandes Números (X̄ₖ → μ)",
            )
            ns_v = res_mc["ns_lgn"]
            banda = 1.96 * res_mc["sd_teo"] / np.sqrt(ns_v)
            ax_l.plot(ns_v, res_mc["prom_acum"], color=AZUL, lw=1.7, label="Trayectoria muestral X̄ₖ")
            ax_l.axhline(res_mc["mu_teo"], color=ROJO, ls="--", lw=1.8, label=f"Media poblacional μ = {res_mc['mu_teo']:.3f}")
            ax_l.fill_between(ns_v, res_mc["mu_teo"] - banda, res_mc["mu_teo"] + banda, color=VERDE, alpha=0.14, label="Embudo ±1.96 σ/√k")
            ax_l.legend(loc="upper right", fontsize=8.2)
            mostrar_figura_segura(fig_lgn)

        with g2:
            fig_tcl, ax_t = _lienzo_prob(
                xlabel="Estadístico estandarizado Zₙ = (X̄ₙ − μ) / (σ/√n)",
                ylabel="Densidad",
                titulo=f"Teorema Central del Límite (n = {n_mc}, M = {m_mc} réplicas)",
            )
            ax_t.hist(res_mc["z_est"], bins=32, density=True, color=AZUL, alpha=0.55, edgecolor=OSCURO, linewidth=0.5, label="Histograma empírico de Zₙ")
            zs_grid = np.linspace(-4.0, 4.0, 250)
            ax_t.plot(zs_grid, [phi_normal(float(z)) for z in zs_grid], color=ROJO, lw=2.5, label="Límite Normal Estándar φ(z)")
            ax_t.set_xlim(-4.2, 4.2)
            ax_t.legend(loc="upper right", fontsize=8.2)
            mostrar_figura_segura(fig_tcl)

        widget_exportar_reporte(
            "Reporte de Probabilidad, Riesgo y Simulación — MATHESIS",
            [
                (
                    f"Modelo Continuo y Medidas de Riesgo ({fam_c})",
                    [
                        f"$$ {info_c['formula_ltx']} $$",
                        f"- **Esperanza:** `{_fmt_num(info_c['media'])}` · **Desviación estándar:** `{_fmt_num(info_c['desv'])}`",
                        f"- **$\\operatorname{{VaR}}_{{{alpha_var:.3g}}}(X)$:** `{_fmt_num(var_val)}` · **$\\operatorname{{TVaR}}_{{{alpha_var:.3g}}}(X)$:** `{_fmt_num(tvar_val)}`",
                    ],
                ),
                (
                    "Convergencia Monte Carlo y Teorema Central del Límite",
                    [
                        f"- **Población:** `{pob_mc}` ($n = {n_mc}$, $M = {m_mc}$ réplicas, semilla `{sem_mc}`)",
                        f"- **Media teórica vs. empírica:** `{res_mc['mu_teo']:.4f}` vs. `{res_mc['media_emp']:.4f}`",
                        f"- **Distancia Kolmogorov–Smirnov frente a $\\mathcal{{N}}(0,1)$:** `{res_mc['ks_dist']:.4f}`",
                    ],
                ),
            ],
            archivo_base="reporte_probabilidad_mathesis",
            key_prefix="prob_rep",
        )
