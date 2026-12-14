# pages/11_Calculo_Actuarial.py
import math

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from matplotlib.ticker import AutoMinorLocator

# 1. CONFIGURACIÓN DE PÁGINA (SIEMPRE PRIMERO)
st.set_page_config(
    page_title="Cálculo Actuarial (Vida) - MATHESIS",
    page_icon="🛡️",
    layout="wide",
)

from actuarial_motor import (  # noqa: E402
    MODELOS_MORTALIDAD,
    TIPOS_SEGURO,
    calcular_conmutados,
    calcular_primas_niveladas,
    generar_tabla_mortalidad,
    prima_stoploss_panjer,
    probabilidades_supervivencia,
    recursion_panjer,
    ruina_cramer_lundberg,
    tabla_reservas,
    valuar_anualidad,
    valuar_seguro,
)
from estilos import (  # noqa: E402
    cargar_estilos_globales,
    encabezado_pagina,
    header_tarjeta,
    mostrar_kpis,
    subheader_tarjeta,
)
from utils import inicializar_estado, mostrar_figura_segura, widget_exportar_reporte  # noqa: E402

try:
    import pandas as pd
    _TIENE_PANDAS = True
except Exception:
    _TIENE_PANDAS = False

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
SIMB_PESO = chr(36)


def _moneda(val: float) -> str:
    return f"{SIMB_PESO}{val:,.2f}"


def _lienzo_act(w=6.8, h=4.4, xlabel="Edad x", ylabel="Valor", titulo=""):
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


def _mostrar_tabla_segura(filas: list[dict], formatos: dict[str, str], max_md: int = 25):
    if _TIENE_PANDAS:
        df = pd.DataFrame(filas)
        st.dataframe(df.style.format(formatos), use_container_width=True, height=360, hide_index=True)
    else:
        if not filas:
            return
        cols = list(filas[0].keys())
        enc = "| " + " | ".join(cols) + " |\n|" + "|".join(["---"] * len(cols)) + "|\n"
        cuerpo = []
        for f in filas[:max_md]:
            celdas = [formatos[c].format(f[c]) if c in formatos else str(f[c]) for c in cols]
            cuerpo.append("| " + " | ".join(celdas) + " |")
        st.markdown(enc + "\n".join(cuerpo))


def _filas_a_csv(filas: list[dict]) -> str:
    if not filas:
        return ""
    cols = list(filas[0].keys())
    lineas = [",".join(cols)]
    for f in filas:
        lineas.append(",".join(str(f[c]) for c in cols))
    return "\n".join(lineas) + "\n"


# ==============================================================================
# ENCABEZADO Y CONFIGURACIÓN BIOMÉTRICA / FINANCIERA GLOBAL DEL MÓDULO
# ==============================================================================
encabezado_pagina(
    "🛡️ Módulo de Cálculo Actuarial — Contingencias de Vida y Riesgo",
    "Tablas regulatorias mexicanas (CNSF EMSSA-09 / CNSF 2000-I) y leyes de Makeham/Gompertz/De Moivre, valores conmutados, seguros de vida, anualidades, reservas de Fackler, riesgo colectivo (Panjer) y ruina.",
)

with st.container(border=True):
    subheader_tarjeta("⚙️ Base Técnica Global (Tabla de Mortalidad y Tasa de Interés Técnico)")
    cfg1, cfg2, cfg3, cfg4 = st.columns([1.8, 0.9, 1.1, 1.1], gap="medium")
    modelo_sel = cfg1.selectbox("Base biométrica / Ley de mortalidad:", list(MODELOS_MORTALIDAD), index=0, key="act_modelo")
    omega_def = 100 if "2000-I" in modelo_sel else 110
    omega_in = int(cfg2.number_input("Edad límite ω:", min_value=50, max_value=125, value=omega_def, step=5, key="act_omega"))

    # Integración con Memoria Compartida del Módulo 6 (Matemáticas Financieras)
    invs_mem = st.session_state.get("mis_inversiones", {})
    opciones_tasa = ["Ingresar tasa técnica manualmente"] + [
        f"Importar TEA de '{k}' ({v.get('tea', 0.055)*100:.3f}%)"
        for k, v in invs_mem.items()
        if isinstance(v, dict) and "tea" in v
    ]
    fuente_i = cfg3.selectbox("Fuente de tasa técnica i:", opciones_tasa, index=0, key="act_fuente_i")
    if fuente_i.startswith("Importar") and invs_mem:
        clave_inv = fuente_i.split("'")[1]
        tasa_tec_pct = float(invs_mem[clave_inv]["tea"]) * 100.0
        with cfg4:
            mostrar_kpis([{"label": "Tasa Técnica (TEA)", "value": f"{tasa_tec_pct:.4f}%"}], max_por_fila=1)
    else:
        tasa_tec_pct = float(cfg4.number_input("Tasa técnica anual i (%):", min_value=0.0, max_value=30.0, value=5.50, step=0.25, format="%.2f", key="act_i_pct"))

    A_mak, B_mak, c_mak = 0.00022, 2.7e-6, 1.124
    if "Makeham" in modelo_sel or "Gompertz" in modelo_sel:
        pm1, pm2, pm3 = st.columns(3)
        if "Makeham" in modelo_sel:
            A_mak = float(pm1.number_input("Parámetro accidental A (≥ 0):", min_value=0.0, max_value=0.05, value=0.00022, step=0.00005, format="%.5f", key="act_A"))
        B_mak = float(pm2.number_input("Parámetro de envejecimiento B (> 0):", min_value=1e-8, max_value=0.01, value=0.000027, step=0.000005, format="%.6f", key="act_B"))
        c_mak = float(pm3.number_input("Factor geométrico c (> 1):", min_value=1.01, max_value=1.30, value=1.10, step=0.005, format="%.4f", key="act_c"))

i_tec = tasa_tec_pct / 100.0
tabla_act = generar_tabla_mortalidad(modelo_sel, radix=100_000.0, omega=omega_in, A_mak=A_mak, B_mak=B_mak, c_mak=c_mak)
conm_act = calcular_conmutados(tabla_act, i_tec)
omega_ef = tabla_act["omega"]

tab_bio, tab_conm, tab_seg, tab_anu, tab_res, tab_riesgo = st.tabs([
    "📋 1. Mortalidad",
    "🔢 2. Conmutados",
    "🛡️ 3. Seguros",
    "💸 4. Anualidades y Primas",
    "🏦 5. Reservas",
    "🏢 6. Riesgo y Ruina",
])


# ==============================================================================
# PESTAÑA 1: TABLA DE MORTALIDAD Y PROBABILIDADES DE SUPERVIVENCIA
# ==============================================================================
with tab_bio:
    cb1, cb2 = st.columns([1.05, 1.35], gap="large")
    with cb1:
        with st.container(border=True):
            header_tarjeta("Probabilidades de Vida, Muerte Diferida y Esperanza")
            x_b = int(st.slider("Edad actual del asegurado (x):", min_value=0, max_value=omega_ef - 1, value=min(35, omega_ef - 1), key="bio_x"))
            p1, p2 = st.columns(2)
            n_b = int(p1.number_input("Plazo temporal n (años):", min_value=1, max_value=max(1, omega_ef + 1 - x_b), value=min(20, max(1, omega_ef - x_b)), step=1, key="bio_n"))
            m_b = int(p2.number_input("Diferimiento m (años):", min_value=0, max_value=max(0, omega_ef - x_b), value=min(10, max(0, omega_ef - x_b)), step=1, key="bio_m"))

            res_bio = probabilidades_supervivencia(tabla_act, x_b, n_b, m_dif=m_b)

            mostrar_kpis([
                {"label": f"Supervivencia (n={n_b}, x={x_b})", "value": f"{res_bio['n_px']:.6f}", "sub": f"Probabilidad de sobrevivir {n_b} años"},
                {"label": f"Mortalidad (n={n_b}, x={x_b})", "value": f"{res_bio['n_qx']:.6f}", "sub": f"Probabilidad de fallecer en {n_b} años"},
                {"label": f"Muerte Diferida (m={m_b}, n={n_b})", "value": f"{res_bio['mn_qx']:.6f}", "sub": f"Fallecer entre edad {x_b + m_b} y {x_b + m_b + n_b}"},
                {"label": f"Esperanza Completa (x={x_b})", "value": f"{res_bio['ex_completa']:.2f} años", "sub": f"Curtata e({x_b}) = {res_bio['ex_curtata']:.2f} años"},
            ], max_por_fila=2)

            st.latex(
                r"{}_{n}p_x = \frac{l_{x+n}}{l_x}, \qquad {}_{m|n}q_x = \frac{l_{x+m} - l_{x+m+n}}{l_x}, \qquad \mathring{e}_x \stackrel{\text{UDD}}{=} e_x + \frac{1}{2}"
            )

    with cb2:
        with st.container(border=True):
            header_tarjeta("Curva de Supervivencia l_x, Fallecimientos d_x y Log-Mortalidad")
            fig_b, (ax_l, ax_q) = plt.subplots(1, 2, figsize=(8.2, 4.1), dpi=110, facecolor=FONDO)
            for ax_i in (ax_l, ax_q):
                ax_i.set_facecolor("#fbfdff")
                ax_i.grid(True, which="major", color=CLARO, lw=0.85, alpha=0.9)
                for s in ("top", "right"):
                    ax_i.spines[s].set_visible(False)

            xs_t = tabla_act["x"]
            ax_l.plot(xs_t, tabla_act["lx"], color=AZUL, lw=2.3, label="Cohorte viva l_x")
            ax_l_twin = ax_l.twinx()
            ax_l_twin.spines["top"].set_visible(False)
            ax_l_twin.fill_between(xs_t, 0, tabla_act["dx"], color=NARANJA, alpha=0.22, label="Defunciones d_x")
            ax_l.axvline(x_b, color=ROJO, ls="--", lw=1.4)
            ax_l.set_title("Supervivencia l_x y Curva d_x", fontsize=9.5, fontweight="bold", color=OSCURO)
            ax_l.set_xlabel("Edad x", fontsize=8.5, fontweight="bold")
            ax_l.set_ylabel("l_x", fontsize=8.5, fontweight="bold", color=AZUL)
            ax_l_twin.set_ylabel("d_x", fontsize=8.5, fontweight="bold", color=NARANJA)

            ax_q.plot(xs_t[:-1], np.log10(np.maximum(tabla_act["qx"][:-1], 1e-8)), color=MORADO, lw=2.2, label="log₁₀(q_x)")
            ax_q.axvline(x_b, color=ROJO, ls="--", lw=1.4, label=f"Edad x = {x_b}")
            ax_q.set_title("Progresión Logarítmica log₁₀(q_x)", fontsize=9.5, fontweight="bold", color=OSCURO)
            ax_q.set_xlabel("Edad x", fontsize=8.5, fontweight="bold")
            ax_q.set_ylabel("log₁₀(q_x)", fontsize=8.5, fontweight="bold")
            ax_q.legend(loc="lower right", fontsize=8)
            fig_b.tight_layout()
            mostrar_figura_segura(fig_b)

    with st.container(border=True):
        subheader_tarjeta("Tabla Biométrica Completa (x, l_x, d_x, q_x, p_x, L_x, T_x, e_x, e̊_x)")
        filas_bio = [
            {
                "x": int(tabla_act["x"][k]),
                "l_x": float(tabla_act["lx"][k]),
                "d_x": float(tabla_act["dx"][k]),
                "q_x": float(tabla_act["qx"][k]),
                "p_x": float(tabla_act["px"][k]),
                "L_x": float(tabla_act["Lx"][k]),
                "T_x": float(tabla_act["Tx"][k]),
                "e_x": float(tabla_act["ex"][k]),
                "e̊_x": float(tabla_act["ex_comp"][k]),
            }
            for k in range(len(tabla_act["x"]))
        ]
        _mostrar_tabla_segura(
            filas_bio,
            {
                "l_x": "{:,.2f}",
                "d_x": "{:,.2f}",
                "q_x": "{:.6f}",
                "p_x": "{:.6f}",
                "L_x": "{:,.2f}",
                "T_x": "{:,.2f}",
                "e_x": "{:.2f}",
                "e̊_x": "{:.2f}",
            },
        )
        st.download_button(
            "⬇️ Descargar Tabla de Mortalidad (.csv)",
            data=_filas_a_csv(filas_bio),
            file_name="tabla_mortalidad_mathesis.csv",
            mime="text/csv",
            key="dl_bio_csv",
        )


# ==============================================================================
# PESTAÑA 2: VALORES CONMUTADOS ACTUARIALES
# ==============================================================================
with tab_conm:
    with st.container(border=True):
        header_tarjeta(f"Tabla de Funciones Conmutadas a Tasa Técnica i = {tasa_tec_pct:.2f}%")
        mostrar_kpis([
            {"label": "Tasa Técnica Anual (i)", "value": f"{tasa_tec_pct:.2f}%"},
            {"label": "Factor de Descuento (v)", "value": f"{conm_act['v']:.6f}", "sub": "v = (1 + i)⁻¹"},
            {"label": "Tasa de Descuento (d)", "value": f"{conm_act['d']:.6f}", "sub": "d = i / (1 + i)"},
        ], max_por_fila=3)
        st.latex(
            r"D_x = v^x l_x, \quad N_x = \sum_{k \ge 0} D_{x+k}, \quad S_x = \sum_{k \ge 0} N_{x+k}, \quad "
            r"C_x = v^{x+1} d_x, \quad M_x = \sum_{k \ge 0} C_{x+k}, \quad R_x = \sum_{k \ge 0} M_{x+k}"
        )
        err_ident = float(np.max(np.abs(conm_act["Mx"] + conm_act["d"] * conm_act["Nx"] - conm_act["Dx"])))
        st.info(
            "✅ **Identidad Actuarial Fundamental Verificada:** Mₓ + d·Nₓ = Dₓ para toda edad x ∈ [0, "
            + str(omega_ef) + "] (error numérico máximo: `" + f"{err_ident:.2e}" + "`)."
        )
        filas_conm = [
            {
                "x": int(conm_act["x"][k]),
                "D_x": float(conm_act["Dx"][k]),
                "N_x": float(conm_act["Nx"][k]),
                "S_x": float(conm_act["Sx"][k]),
                "C_x": float(conm_act["Cx"][k]),
                "M_x": float(conm_act["Mx"][k]),
                "R_x": float(conm_act["Rx"][k]),
            }
            for k in range(len(conm_act["x"]))
        ]
        _mostrar_tabla_segura(
            filas_conm,
            {
                "D_x": "{:,.4f}",
                "N_x": "{:,.4f}",
                "S_x": "{:,.4f}",
                "C_x": "{:,.4f}",
                "M_x": "{:,.4f}",
                "R_x": "{:,.4f}",
            },
        )
        st.download_button(
            "⬇️ Descargar Valores Conmutados (.csv)",
            data=_filas_a_csv(filas_conm),
            file_name="conmutados_actuariales_mathesis.csv",
            mime="text/csv",
            key="dl_conm_csv",
        )


# ==============================================================================
# PESTAÑA 3: SEGUROS DE VIDA (PRIMA ÚNICA NETA Y VARIANZA DE LA PÓLIZA)
# ==============================================================================
with tab_seg:
    cs1, cs2 = st.columns([1.1, 1.3], gap="large")
    with cs1:
        with st.container(border=True):
            header_tarjeta("Valuación de Seguros de Vida (Valor Presente Actuarial)")
            tipo_s = st.selectbox("Cobertura asegurada:", list(TIPOS_SEGURO), key="seg_tipo")
            s1, s2 = st.columns(2)
            x_seg = int(s1.number_input("Edad de contratación (x):", min_value=0, max_value=omega_ef - 1, value=min(35, omega_ef - 1), step=1, key="seg_x"))
            sa_seg = float(s2.number_input("Suma Asegurada (SA):", min_value=1000.0, value=500_000.0, step=50_000.0, format="%.2f", key="seg_sa"))

            n_seg, m_seg = 20, 10
            if "n años" in tipo_s:
                n_seg = int(st.number_input("Plazo de cobertura n (años):", min_value=1, max_value=max(1, omega_ef + 1 - x_seg), value=min(20, max(1, omega_ef - x_seg)), step=1, key="seg_n"))
            if "Diferido" in tipo_s:
                m_seg = int(st.number_input("Periodo de diferimiento m (años):", min_value=1, max_value=max(1, omega_ef - x_seg), value=min(10, max(1, omega_ef - x_seg)), step=1, key="seg_m"))

            mod_pago_s = st.radio(
                "Momento de pago del beneficio por fallecimiento:",
                ["Discreto (al final del año de fallecimiento)", "Continuo (al instante del fallecimiento, aproximación UDD)"],
                key="seg_udd",
            )
            es_udd = mod_pago_s.startswith("Continuo")

            res_seg = valuar_seguro(
                tabla_act,
                i_tec,
                tipo=tipo_s,
                x=x_seg,
                n=n_seg,
                m_dif=m_seg,
                suma_asegurada=sa_seg,
                continuo_udd=es_udd,
            )

            st.divider()
            kpis_seg = [
                {"label": "Prima Única Neta (PUN)", "value": _moneda(res_seg["prima_unica_neta"]), "sub": f"SA = {_moneda(sa_seg)}"},
                {"label": "Factor Unitario (A)", "value": f"{res_seg['a1_unitario']:.6f}", "sub": "VPA por unidad de SA"},
            ]
            if not math.isnan(res_seg["var_unitaria"]):
                kpis_seg.extend([
                    {"label": "Segundo Momento (²A)", "value": f"{res_seg['a2_unitario']:.6f}", "sub": "Evaluado a v²"},
                    {"label": "Riesgo Individual σ(Z)", "value": _moneda(res_seg["desv_est_poliza"]), "sub": "Desviación estándar por póliza"},
                ])
            mostrar_kpis(kpis_seg, max_por_fila=2)
            if not math.isnan(res_seg["var_unitaria"]):
                st.latex(r"\operatorname{Var}(Z) = SA^2 \cdot \left({}^{2}A - A^2\right), \qquad {}^{2}A\text{ evaluado a } v^2 = (1+i)^{-2}")

    with cs2:
        with st.container(border=True):
            header_tarjeta("Sensibilidad de la Prima Única Neta respecto a la Edad x")
            edades_grid = np.arange(0, max(2, omega_ef - (n_seg if "n años" in tipo_s else 0)), dtype=int)
            puns_grid = [
                valuar_seguro(tabla_act, i_tec, tipo=tipo_s, x=int(xe), n=n_seg, m_dif=m_seg, suma_asegurada=sa_seg, continuo_udd=es_udd)["prima_unica_neta"]
                for xe in edades_grid
            ]
            fig_s, ax_s = _lienzo_act(xlabel="Edad de emisión (x)", ylabel=f"Prima Única Neta ({SIMB_PESO})", titulo=f"Perfil de Costo Actuarial — {tipo_s.split('(')[0].strip()}")
            ax_s.plot(edades_grid, puns_grid, color=AZUL, lw=2.5, label="PUN(x)")
            if x_seg in edades_grid:
                ax_s.plot([x_seg], [res_seg["prima_unica_neta"]], "o", color=ROJO, ms=8.5, zorder=7, label=f"Edad x={x_seg} ({_moneda(res_seg['prima_unica_neta'])})")
            ax_s.legend(loc="upper left", fontsize=8.5)
            mostrar_figura_segura(fig_s)


# ==============================================================================
# PESTAÑA 4: ANUALIDADES CONTINGENTES Y PRIMAS NETAS / COMERCIALES
# ==============================================================================
with tab_anu:
    ca1, ca2 = st.columns(2, gap="large")
    with ca1:
        with st.container(border=True):
            header_tarjeta("1. Valuación de Anualidades Contingentes de Vida")
            a1, a2 = st.columns(2)
            mod_an = a1.radio("Modalidad:", ["Anticipada (ä)", "Vencida (a)"], horizontal=True, key="anu_mod")
            cobert_an = a2.selectbox("Duración:", ["Vitalicia", "Temporal a n años", "Vitalicia Diferida m años"], key="anu_cob")

            a3, a4, a5 = st.columns(3)
            x_an = int(a3.number_input("Edad (x):", min_value=0, max_value=omega_ef - 1, value=min(40, omega_ef - 1), step=1, key="anu_x"))
            renta_an = float(a4.number_input("Renta Anual R:", min_value=100.0, value=120_000.0, step=10_000.0, format="%.2f", key="anu_R"))
            frec_m_map = {"Anual (m=1)": 1, "Semestral (m=2)": 2, "Trimestral (m=4)": 4, "Mensual (m=12)": 12}
            m_frac = frec_m_map[a5.selectbox("Frecuencia m:", list(frec_m_map.keys()), index=3, key="anu_m_frac")]

            n_an_p = None
            m_dif_an = 0
            if cobert_an.startswith("Temporal"):
                n_an_p = int(st.number_input("Plazo temporal n (años):", min_value=1, max_value=max(1, omega_ef + 1 - x_an), value=min(15, max(1, omega_ef - x_an)), step=1, key="anu_n"))
            elif "Diferida" in cobert_an:
                m_dif_an = int(st.number_input("Diferimiento m (años):", min_value=1, max_value=max(1, omega_ef - x_an), value=min(10, max(1, omega_ef - x_an)), step=1, key="anu_md"))

            res_anu = valuar_anualidad(conm_act, x_an, n=n_an_p, m_dif=m_dif_an, anticipada=mod_an.startswith("Anticipada"), m_pagos_anio=m_frac)

            st.divider()
            mostrar_kpis([
                {"label": "Factor Unitario Anual", "value": f"{res_anu['valor_anual']:.6f}", "sub": mod_an},
                {"label": f"Factor Fraccionario (m={m_frac})", "value": f"{res_anu['valor_fraccionario']:.6f}", "sub": "Aproximación de Woolhouse"},
                {"label": "VPA Renta Anual", "value": _moneda(renta_an * res_anu["valor_anual"]), "sub": f"R = {_moneda(renta_an)}/año"},
                {"label": f"VPA Fraccionaria ({m_frac}/año)", "value": _moneda(renta_an * res_anu["valor_fraccionario"]), "sub": f"Pago: {_moneda(renta_an / m_frac)}"},
            ], max_por_fila=2)
            st.latex(r"\ddot{a}_x = \frac{N_x}{D_x}, \qquad \ddot{a}_x^{(m)} \approx \ddot{a}_x - \frac{m - 1}{2m}, \qquad A_x + d\,\ddot{a}_x = 1")

    with ca2:
        with st.container(border=True):
            header_tarjeta("2. Prima Neta Nivelada (P) y Prima Comercial (G)")
            plan_p = st.selectbox(
                "Plan de seguro:",
                ["Ordinario de Vida Entera", "Temporal a n años", "Dotal Mixto a n años", "Dotal Puro a n años"],
                key="pri_plan",
            )
            p1, p2 = st.columns(2)
            x_pr = int(p1.number_input("Edad del asegurado (x):", min_value=0, max_value=omega_ef - 1, value=min(35, omega_ef - 1), step=1, key="pri_x"))
            sa_pr = float(p2.number_input("Suma Asegurada (SA):", min_value=1000.0, value=500_000.0, step=50_000.0, format="%.2f", key="pri_sa"))

            p3, p4 = st.columns(2)
            if plan_p.startswith("Ordinario"):
                n_cob_pr = omega_ef + 1 - x_pr
                p3.info(f"Cobertura vitalicia ({n_cob_pr} años máx.)")
            else:
                n_cob_pr = int(p3.number_input("Años de cobertura (n):", min_value=1, max_value=max(1, omega_ef + 1 - x_pr), value=min(20, max(1, omega_ef - x_pr)), step=1, key="pri_n"))
            h_pag_pr = int(p4.number_input("Plazo de pago de primas h (≤ n):", min_value=1, max_value=max(1, n_cob_pr), value=min(20 if plan_p.startswith("Ordinario") else n_cob_pr, max(1, n_cob_pr)), step=1, key="pri_h"))

            subheader_tarjeta("Recargos para Prima Comercial de Tarifa")
            g1, g2, g3 = st.columns(3)
            adq_pct = float(g1.number_input("Adquisición α (% SA):", min_value=0.0, max_value=15.0, value=1.5, step=0.25, key="pri_adq"))
            adm_pct = float(g2.number_input("Administración β (% SA):", min_value=0.0, max_value=5.0, value=0.20, step=0.05, key="pri_adm"))
            cob_pct = float(g3.number_input("Cobranza γ (% G):", min_value=0.0, max_value=60.0, value=12.0, step=1.0, key="pri_gam"))

            res_pri = calcular_primas_niveladas(
                tabla_act,
                i_tec,
                tipo_plan=plan_p,
                x=x_pr,
                n_cobertura=n_cob_pr,
                h_pagos=h_pag_pr,
                suma_asegurada=sa_pr,
                gasto_adq_pct=adq_pct,
                gasto_adm_pct=adm_pct,
                recargo_prima_pct=cob_pct,
            )

            st.divider()
            mostrar_kpis([
                {"label": "Prima Única Neta (PUN)", "value": _moneda(res_pri["prima_unica_neta"]), "sub": "Pago único al inicio"},
                {"label": "Prima Neta Nivelada (P)", "value": _moneda(res_pri["prima_neta_anual"]), "sub": f"Anual durante h = {h_pag_pr} años"},
                {"label": "Prima Comercial / Tarifa (G)", "value": _moneda(res_pri["prima_comercial_anual"]), "sub": "Incluye gastos y recargos"},
            ], max_por_fila=2)
            st.latex(r"P = \frac{SA \cdot A}{\ddot{a}_{x:\overline{h}|}}, \qquad G = \frac{SA \cdot \left(A + \alpha + \beta\,\ddot{a}_{\text{vig}}\right)}{(1 - \gamma)\,\ddot{a}_{x:\overline{h}|}}")


# ==============================================================================
# PESTAÑA 5: RESERVAS MATEMÁTICAS PROSPECTIVAS / RETROSPECTIVAS Y FACKLER
# ==============================================================================
with tab_res:
    with st.container(border=True):
        header_tarjeta("Evolución de la Reserva Matemática (_tV): Equivalencia Prospectiva ≡ Retrospectiva")
        rv1, rv2, rv3, rv4, rv5 = st.columns([1.5, 0.85, 0.9, 0.9, 1.1], gap="medium")
        plan_rv = rv1.selectbox(
            "Contrato a reservar:",
            ["Dotal Mixto a n años", "Temporal a n años", "Ordinario de Vida Entera", "Dotal Puro a n años"],
            index=0,
            key="rv_plan",
        )
        x_rv = int(rv2.number_input("Edad inicial (x):", min_value=0, max_value=omega_ef - 1, value=min(35, omega_ef - 1), step=1, key="rv_x"))
        max_pl_rv = max(1, omega_ef + 1 - x_rv)
        if plan_rv.startswith("Ordinario"):
            n_rv = max_pl_rv
            rv3.info(f"Vitalicio ({n_rv} a.)")
        else:
            n_rv = int(rv3.number_input("Cobertura (n):", min_value=1, max_value=max_pl_rv, value=min(20, max_pl_rv), step=1, key="rv_n"))
        h_rv = int(rv4.number_input("Pagos (h ≤ n):", min_value=1, max_value=n_rv, value=min(n_rv if not plan_rv.startswith("Ordinario") else min(20, n_rv), n_rv), step=1, key="rv_h"))
        sa_rv = float(rv5.number_input("Suma Asegurada (SA):", min_value=1000.0, value=500_000.0, step=50_000.0, format="%.2f", key="rv_sa"))

        res_rv = tabla_reservas(
            tabla_act,
            i_tec,
            tipo_plan=plan_rv,
            x=x_rv,
            n_cobertura=n_rv,
            h_pagos=h_rv,
            suma_asegurada=sa_rv,
        )
        filas_rv = res_rv["filas"]

        mostrar_kpis([
            {"label": "Prima Neta Anual Nivelada (P)", "value": _moneda(res_rv["prima_neta_anual"]), "sub": f"Pagadera durante h = {h_rv} años"},
            {"label": f"Reserva Final en t = {res_rv['horizonte']}", "value": _moneda(filas_rv[-1]["reserva_pros"]), "sub": plan_rv},
            {"label": "Máx |Prospectiva − Retrospectiva|", "value": f"{res_rv['max_dif_pros_retro']:.2e}", "sub": "Equivalencia actuarial verificada"},
        ], max_por_fila=3)

        gr1, gr2 = st.columns([1.2, 1.0], gap="large")
        with gr1:
            ts_r = [f["t"] for f in filas_rv]
            vs_p = [f["reserva_pros"] for f in filas_rv]
            nars = [f["nar"] for f in filas_rv]
            fig_r, ax_r = _lienzo_act(xlabel="Duración de la póliza t (años)", ylabel=f"Monto ({SIMB_PESO})", titulo=f"Trayectoria de la Reserva Matemática _tV y Capital en Riesgo — {plan_rv}")
            ax_r.plot(ts_r, vs_p, "o-", color=AZUL, lw=2.4, ms=4.2, label="Reserva Matemática _tV (Prospectiva = Retrospectiva)")
            ax_r.plot(ts_r[:-1], nars[:-1], "s--", color=NARANJA, lw=1.9, ms=3.5, label="Capital en Riesgo NAR_t = Beneficio − _{t+1}V")
            if h_rv < res_rv["horizonte"]:
                ax_r.axvline(h_rv, color=VERDE, ls=":", lw=1.6, label=f"Fin de pago de primas (h = {h_rv})")
            ax_r.legend(loc="best", fontsize=8.2)
            mostrar_figura_segura(fig_r)

        with gr2:
            ts_bar = [f["t"] for f in filas_rv[:-1]]
            p_riesgo = [f["prima_riesgo"] for f in filas_rv[:-1]]
            p_ahorro = [f["prima_ahorro"] for f in filas_rv[:-1]]
            fig_f, ax_f = _lienzo_act(xlabel="Año póliza t", ylabel=f"Componentes de Prima ({SIMB_PESO})", titulo="Descomposición de Fackler: Prima de Riesgo vs. Prima de Ahorro")
            ax_f.plot(ts_bar, p_riesgo, color=ROJO, lw=2.2, label="Prima Natural de Riesgo v·q_{x+t}·NAR_t")
            ax_f.plot(ts_bar, p_ahorro, color=VERDE, lw=2.2, label="Prima de Ahorro (v·_{t+1}V − _tV)")
            ax_f.axhline(0.0, color=OSCURO, lw=1.0, ls=":")
            ax_f.legend(loc="best", fontsize=8.2)
            mostrar_figura_segura(fig_f)

        st.latex(
            r"{}_{t}V^{\text{pros}} = \text{VPAB}_{x+t} - P\,\ddot{a}_{x+t:\overline{h-t}|} \;\equiv\; "
            r"{}_{t}V^{\text{retro}} = \frac{P(N_x - N_{x+\min(t,h)}) - SA(M_x - M_{x+t})}{D_{x+t}}, \qquad "
            r"({}_{t}V + P_t)(1+i) = q_{x+t}\,SA + p_{x+t}\,{}_{t+1}V"
        )

        filas_tabla_rv = [
            {
                "t": f["t"],
                "Edad x+t": f["edad"],
                "Prima P_t": f["prima_t"],
                "Reserva Pros.": f["reserva_pros"],
                "Reserva Retro.": f["reserva_retro"],
                "Prima Riesgo": f["prima_riesgo"],
                "Prima Ahorro": f["prima_ahorro"],
                "Suma en Riesgo": f["nar"],
            }
            for f in filas_rv
        ]
        _mostrar_tabla_segura(
            filas_tabla_rv,
            {
                "Prima P_t": f"{SIMB_PESO}{{:,.2f}}",
                "Reserva Pros.": f"{SIMB_PESO}{{:,.2f}}",
                "Reserva Retro.": f"{SIMB_PESO}{{:,.2f}}",
                "Prima Riesgo": f"{SIMB_PESO}{{:,.2f}}",
                "Prima Ahorro": f"{SIMB_PESO}{{:,.2f}}",
                "Suma en Riesgo": f"{SIMB_PESO}{{:,.2f}}",
            },
        )
        st.download_button(
            "⬇️ Descargar Tabla de Reservas (.csv)",
            data=_filas_a_csv(filas_tabla_rv),
            file_name="reservas_matematicas_mathesis.csv",
            mime="text/csv",
            key="dl_rv_csv",
        )

        widget_exportar_reporte(
            "Reporte de Cálculo Actuarial y Reservas — MATHESIS",
            [
                (
                    "Base Técnica y Plan Asegurado",
                    [
                        f"- **Base biométrica:** {modelo_sel} (ω = {omega_ef})",
                        f"- **Tasa técnica anual:** i = {tasa_tec_pct:.2f}%, v = {conm_act['v']:.6f}, d = {conm_act['d']:.6f}",
                        f"- **Contrato:** {plan_rv}, edad x = {x_rv}, cobertura n = {res_rv['horizonte']}, pagos h = {res_rv['h_pagos']}, SA = {_moneda(sa_rv)}",
                    ],
                ),
                (
                    "Prima Neta y Verificación de Reservas",
                    [
                        f"- **Prima Neta Anual Nivelada (P):** `{_moneda(res_rv['prima_neta_anual'])}`",
                        f"- **Diferencia máxima Prospectiva vs. Retrospectiva:** `{res_rv['max_dif_pros_retro']:.2e}`",
                        r"$$\; {}_{t}V^{\text{pros}} = \text{VPAB}_{x+t} - P\,\ddot{a}_{x+t:\overline{h-t}|} \equiv {}_{t}V^{\text{retro}} \;$$",
                    ],
                ),
            ],
            archivo_base="reporte_actuarial_vida",
            key_prefix="act_rep",
        )


# ==============================================================================
# PESTAÑA 6: RIESGO COLECTIVO (PANJER), REASEGURO STOP-LOSS Y RUINA (LUNDBERG)
# ==============================================================================
with tab_riesgo:
    sub_pan, sub_rui = st.tabs([
        "📦 1. Riesgo Colectivo (Panjer) y Stop-Loss",
        "📉 2. Teoría de la Ruina (Cramér–Lundberg)",
    ])

    with sub_pan:
        with st.container(border=True):
            header_tarjeta("Modelo Colectivo de Riesgo (Clase (a, b, 0) de Panjer) y Contrato Stop-Loss XL")
            cp1, cp2 = st.columns([1.05, 1.35], gap="large")
            with cp1:
                fam_frec = st.selectbox("Distribución de Frecuencia N — Clase (a, b, 0):", ["Poisson", "Binomial Negativa", "Binomial"], key="pan_fam")
                par_frec: dict = {}
                if fam_frec == "Poisson":
                    par_frec["lam"] = float(st.number_input("Frecuencia esperada λ:", min_value=0.1, max_value=80.0, value=4.0, step=0.5, key="pan_lam"))
                elif fam_frec == "Binomial Negativa":
                    f1, f2 = st.columns(2)
                    par_frec["r"] = float(f1.number_input("Parámetro de dispersión r (> 0):", min_value=0.2, max_value=50.0, value=3.0, step=0.5, key="pan_r"))
                    par_frec["p"] = float(f2.slider("Parámetro p:", min_value=0.10, max_value=0.95, value=0.45, step=0.05, key="pan_p"))
                else:
                    f1, f2 = st.columns(2)
                    par_frec["m"] = int(f1.number_input("Pólizas en cartera m:", min_value=1, max_value=120, value=15, step=1, key="pan_m"))
                    par_frec["q"] = float(f2.slider("Probabilidad de reclamo q:", min_value=0.01, max_value=0.90, value=0.20, step=0.01, key="pan_q"))

                sev_str = st.text_input(
                    "Probabilidades de severidad discreta f₀, f₁, f₂, …, f_M (separadas por comas):",
                    value="0.0, 0.40, 0.30, 0.20, 0.10",
                    help="Ejemplo: 0.0, 0.4, 0.3, 0.2, 0.1 corresponde a P(X=1)=0.4, P(X=2)=0.3, P(X=3)=0.2, P(X=4)=0.1.",
                    key="pan_sev",
                )
                subheader_tarjeta("Parámetros del Reaseguro No Proporcional (Stop-Loss / Capa XL)")
                xl1, xl2, xl3 = st.columns(3)
                ret_d = int(xl1.number_input("Prioridad / Deducible d:", min_value=0, max_value=1000, value=8, step=1, key="pan_d"))
                lim_L = int(xl2.number_input("Límite de capa L (0 = ilimitado):", min_value=0, max_value=1000, value=10, step=1, key="pan_L"))
                alpha_pan = float(xl3.slider("Confianza α (VaR):", min_value=0.80, max_value=0.995, value=0.95, step=0.005, key="pan_alpha"))

            try:
                f_vec = [float(x.strip()) for x in sev_str.split(",") if x.strip()]
                res_pan = recursion_panjer(fam_frec, par_frec, f_vec, alpha_riesgo=alpha_pan)
                res_xl = prima_stoploss_panjer(res_pan, retencion_d=ret_d, limite_capa=(lim_L if lim_L > 0 else None))

                with cp1:
                    st.latex(
                        r"g_s = \frac{1}{1 - a f_0}\sum_{j=1}^{\min(s, M)}\left(a + \frac{b\,j}{s}\right)f_j\,g_{s-j}, \qquad "
                        r"\pi_{SL}(d) = \mathbb{E}[(S - d)_+]"
                    )

                with cp2:
                    s_vals = res_pan["s"]
                    g_vals = res_pan["pmf"]
                    idx_vis = min(len(s_vals), int(np.searchsorted(res_pan["cdf"], 0.999)) + 3)
                    s_vis, g_vis = s_vals[:idx_vis], g_vals[:idx_vis]
                    fig_p, ax_p = _lienzo_act(xlabel="Siniestralidad agregada S", ylabel="P(S = s)", titulo=f"Distribución Compuesta Exacta de S (Panjer — {fam_frec})")
                    col_bars = [ROJO if s >= ret_d else AZUL for s in s_vis]
                    ax_p.bar(s_vis, g_vis, width=0.72, color=col_bars, alpha=0.86)
                    ax_p.axvline(res_pan["es_teo"], color=VERDE, ls="--", lw=1.8, label=f"E[S] = {res_pan['es_teo']:.2f}")
                    ax_p.axvline(ret_d, color=ROJO, ls="-.", lw=1.8, label=f"Prioridad Stop-Loss d = {ret_d}")
                    if lim_L > 0:
                        ax_p.axvline(ret_d + lim_L, color=MORADO, ls=":", lw=1.8, label=f"Techo d + L = {ret_d + lim_L}")
                    ax_p.legend(loc="upper right", fontsize=8.2)
                    mostrar_figura_segura(fig_p)

                st.divider()
                mostrar_kpis([
                    {"label": "Siniestro Esperado E[S]", "value": f"{res_pan['es_teo']:.4f}", "sub": f"Desv. estándar σ(S) = {res_pan['sds_teo']:.4f}"},
                    {"label": f"VaR ({alpha_pan * 100:.1f}%)", "value": f"{res_pan['var_s']:.2f}", "sub": f"TVaR = {res_pan['tvar_s']:.4f}"},
                    {"label": "Prima Pura Cedida E[S_ced]", "value": f"{res_xl['prima_pura_cedida']:.4f}", "sub": f"{res_xl['pct_cedido']:.1f}% de E[S]"},
                    {"label": "Retención Neta E[S_ret]", "value": f"{res_xl['esperanza_retenida']:.4f}", "sub": f"Prioridad d = {ret_d}"},
                ], max_por_fila=4)
            except Exception as exc_pan:
                st.error("Verifique las probabilidades de severidad ingresadas: " + str(exc_pan))

    with sub_rui:
        with st.container(border=True):
            header_tarjeta("Teoría de la Ruina en Tiempo Continuo: Coeficiente de Ajuste R y Cota de Lundberg")
            cr1, cr2 = st.columns([1.05, 1.35], gap="large")
            with cr1:
                modo_r = st.radio(
                    "Modelo de severidad individual X:",
                    ["Exponencial (solución exacta cerrada ψ(u))", "Discreta general (resolución numérica de M_X(R))"],
                    key="rui_modo",
                )
                theta_r = float(st.slider("Recargo relativo de seguridad θ (> 0):", min_value=0.02, max_value=1.50, value=0.25, step=0.01, key="rui_th"))
                cap_u = float(st.number_input("Capital / Reserva inicial de solvencia u:", min_value=0.0, max_value=500.0, value=10.0, step=1.0, key="rui_u"))
                if modo_r.startswith("Exponencial"):
                    med_exp_r = float(st.number_input("Severidad media μ_X = 1/β:", min_value=0.1, max_value=100.0, value=2.0, step=0.25, key="rui_mu"))
                    sev_r_vec = None
                else:
                    med_exp_r = 1.0
                    txt_sr = st.text_input("Probabilidades f₀, f₁, …, f_M:", value="0.0, 0.5, 0.3, 0.2", key="rui_fvec")
                    sev_r_vec = [float(x.strip()) for x in txt_sr.split(",") if x.strip()]

                res_ru = ruina_cramer_lundberg(modo_r, recargo_theta=theta_r, capital_u=cap_u, media_exp=med_exp_r, probs_sev=sev_r_vec)
                st.latex(r"1 + (1 + \theta)\mu_X R = M_X(R), \qquad \psi(u) = P\!\left(\inf_{t \ge 0} U(t) < 0 \;\middle|\; U(0)=u\right) \le e^{-R u}")

                psi_str = f"{res_ru['psi_exacta'] * 100:.3f}%" if not math.isnan(res_ru["psi_exacta"]) else "Acotada por Lundberg"
                mostrar_kpis([
                    {"label": "Coeficiente de Lundberg (R)", "value": f"{res_ru['R']:.6f}"},
                    {"label": "Cota Superior de Lundberg", "value": f"{res_ru['cota_lundberg'] * 100:.3f}%", "sub": f"exp(−R · {cap_u:g})"},
                    {"label": "Probabilidad Exacta ψ(u)", "value": psi_str, "sub": f"Capital inicial u = {cap_u:g}"},
                ], max_por_fila=2)

            with cr2:
                fig_ru, ax_ru = _lienzo_act(xlabel="Capital inicial u", ylabel="Probabilidad de Ruina ψ(u)", titulo=f"Decaimiento Exponencial de la Probabilidad de Ruina (θ = {theta_r*100:.0f}%)")
                ax_ru.plot(res_ru["us_grid"], res_ru["cota_grid"], color=ROJO, lw=2.3, ls="--", label=f"Cota de Lundberg e^(-R u) (R={res_ru['R']:.4f})")
                if res_ru["exacta_grid"] is not None:
                    ax_ru.plot(res_ru["us_grid"], res_ru["exacta_grid"], color=AZUL, lw=2.5, label="Probabilidad Exacta ψ(u) = (1+θ)⁻¹ e^(-R u)")
                    ax_ru.plot([cap_u], [res_ru["psi_exacta"]], "o", color=AZUL, ms=8.5, zorder=7)
                ax_ru.plot([cap_u], [res_ru["cota_lundberg"]], "s", color=ROJO, ms=7.5, zorder=7, label=f"Capital actual u = {cap_u:g}")
                ax_ru.set_ylim(0.0, 1.04)
                ax_ru.legend(loc="upper right", fontsize=8.2)
                mostrar_figura_segura(fig_ru)
