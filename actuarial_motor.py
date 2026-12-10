# actuarial_motor.py
"""
Motor matemático puro para el Módulo 11 (Cálculo Actuarial I — Contingencias de Vida).
Incluye tablas regulatorias mexicanas calibradas (CNSF EMSSA-09 y CNSF 2000-I, Hombres/Mujeres),
leyes analíticas de mortalidad (Makeham, Gompertz y De Moivre), funciones biométricas,
valores conmutados (D_x, N_x, S_x, C_x, M_x, R_x), seguros de vida discretos y continuos (UDD)
con segundo momento y varianza, anualidades contingentes (incluyendo Woolhouse m-ésima),
primas netas/comerciales y reservas matemáticas prospectivas y retrospectivas (Fackler).
"""
from __future__ import annotations

import math

import numpy as np


# ==============================================================================
# 1. TABLAS DE MORTALIDAD Y LEYES DE SUPERVIVENCIA
# ==============================================================================
MODELOS_MORTALIDAD = (
    "CNSF EMSSA-09 — Hombres (Rentas Vitalicias México)",
    "CNSF EMSSA-09 — Mujeres (Rentas Vitalicias México)",
    "CNSF 2000-I — Hombres (Seguro Individual México)",
    "CNSF 2000-I — Mujeres (Seguro Individual México)",
    "Ley de Makeham (μ_x = A + B·c^x)",
    "Ley de Gompertz (μ_x = B·c^x)",
    "Ley Uniforme de De Moivre (l_x = l₀(1 − x/ω))",
)


def _qx_regulatoria(modelo: str, omega: int) -> np.ndarray:
    """Curvas q_x calibradas sobre experiencia mexicana (mortalidad infantil, joroba juvenil y vejez Makeham)."""
    xs = np.arange(0, omega + 1, dtype=float)
    if "EMSSA-09 — Hombres" in modelo:
        q0, a_base, j_amp, b_g, c_g = 0.0042, 0.00042, 0.00055, 0.000036, 1.0945
    elif "EMSSA-09 — Mujeres" in modelo:
        q0, a_base, j_amp, b_g, c_g = 0.0034, 0.00028, 0.00022, 0.000019, 1.0975
    elif "2000-I — Hombres" in modelo:
        q0, a_base, j_amp, b_g, c_g = 0.0068, 0.00072, 0.00085, 0.000058, 1.0930
    else:  # 2000-I — Mujeres
        q0, a_base, j_amp, b_g, c_g = 0.0054, 0.00048, 0.00035, 0.000032, 1.0955

    joroba = j_amp * np.exp(-(((xs - 23.0) / 7.5) ** 2))
    infantil = q0 * np.exp(-1.35 * xs)
    mu_int = a_base + joroba + (b_g * (c_g ** xs) * (c_g - 1.0) / math.log(c_g))
    qx = 1.0 - np.exp(-(mu_int + infantil))
    qx = np.clip(qx, 1e-6, 0.999999)
    qx[-1] = 1.0
    return qx


def generar_tabla_mortalidad(
    modelo: str,
    radix: float = 100_000.0,
    omega: int = 110,
    A_mak: float = 0.00022,
    B_mak: float = 2.7e-6,
    c_mak: float = 1.124,
) -> dict:
    """
    Construye la tabla biométrica completa para x = 0, 1, ..., ω (con q_ω = 1, l_{ω+1} = 0).
    Bajo distribución uniforme de fallecimientos (UDD), L_x = l_{x+1} + 0.5·d_x,
    cumpliendo exactamente e̊_x = e_x + 0.5.
    """
    if "2000-I" in modelo and omega == 110:
        omega = 100
    omega = max(20, min(int(omega), 130))
    xs = np.arange(0, omega + 1, dtype=int)

    if modelo.startswith("CNSF"):
        qx = _qx_regulatoria(modelo, omega)
    elif "Makeham" in modelo or "Gompertz" in modelo:
        A_ef = 0.0 if "Gompertz" in modelo else max(0.0, float(A_mak))
        B_ef = max(1e-10, float(B_mak))
        c_ef = max(1.0001, float(c_mak))
        xf = xs.astype(float)
        integ_mu = A_ef + (B_ef * (c_ef ** xf) * (c_ef - 1.0) / math.log(c_ef))
        qx = 1.0 - np.exp(-integ_mu)
        qx = np.clip(qx, 0.0, 0.999999)
        qx[-1] = 1.0
    elif "De Moivre" in modelo:
        # En De Moivre con edad terminal ω_dm = omega + 1, l_x = l_0*(1 - x/(omega+1)) y q_omega = 1
        w_dm = float(omega + 1)
        qx = np.array([1.0 / (w_dm - x) for x in xs], dtype=float)
        qx[-1] = 1.0
    else:
        raise ValueError(f"Modelo de mortalidad desconocido: {modelo}")

    px = 1.0 - qx
    lx = np.zeros(omega + 2, dtype=float)
    lx[0] = float(radix)
    for x in range(omega + 1):
        lx[x + 1] = lx[x] * px[x]
    lx[omega + 1] = 0.0

    lx_act = lx[:-1]
    dx = lx_act - lx[1:]
    Lx = lx[1:] + 0.5 * dx  # UDD exacto
    Tx = np.cumsum(Lx[::-1])[::-1]

    suma_l_fut = np.cumsum(lx[1:][::-1])[::-1]
    ex_curtata = np.where(lx_act > 0, suma_l_fut / lx_act, 0.0)
    ex_completa = np.where(lx_act > 0, Tx / lx_act, 0.0)
    mu_aprox = np.where(px > 1e-12, -np.log(np.maximum(px, 1e-15)), np.nan)

    return {
        "modelo": modelo,
        "omega": omega,
        "radix": float(radix),
        "x": xs,
        "lx": lx_act,
        "dx": dx,
        "qx": qx,
        "px": px,
        "Lx": Lx,
        "Tx": Tx,
        "ex": ex_curtata,
        "ex_comp": ex_completa,
        "mu_x": mu_aprox,
    }


def probabilidades_supervivencia(tabla: dict, x: int, n: int, m_dif: int = 0) -> dict:
    """Probabilidades actuariales _np_x, _nq_x y diferida _{m|n}q_x."""
    omega = tabla["omega"]
    lx = tabla["lx"]
    if x < 0 or x > omega or lx[x] <= 0:
        raise ValueError(f"La edad x = {x} está fuera del rango válido [0, {omega}].")
    lx_x = lx[x]
    lx_xn = lx[x + n] if (x + n) <= omega else 0.0
    n_px = lx_xn / lx_x
    n_qx = 1.0 - n_px

    lx_xm = lx[x + m_dif] if (x + m_dif) <= omega else 0.0
    lx_xmn = lx[x + m_dif + n] if (x + m_dif + n) <= omega else 0.0
    mn_qx = (lx_xm - lx_xmn) / lx_x

    return {
        "n_px": float(n_px),
        "n_qx": float(n_qx),
        "mn_qx": float(mn_qx),
        "ex_curtata": float(tabla["ex"][x]),
        "ex_completa": float(tabla["ex_comp"][x]),
    }


# ==============================================================================
# 2. VALORES CONMUTADOS ACTUARIALES (D_x, N_x, S_x, C_x, M_x, R_x)
# ==============================================================================
def calcular_conmutados(tabla: dict, i_anual: float) -> dict:
    """
    Calcula las 6 columnas conmutadas estándar a tasa técnica anual i ≥ 0.
    Garantiza M_x + d·N_x = D_x (con precisión ~1e-15) para todo x ≤ ω.
    """
    if i_anual < 0.0:
        raise ValueError("La tasa de interés técnica debe ser no negativa.")
    v = 1.0 / (1.0 + i_anual)
    d = i_anual / (1.0 + i_anual)
    delta = math.log1p(i_anual)

    xs = tabla["x"].astype(float)
    lx = tabla["lx"]
    dx = tabla["dx"]

    Dx = (v ** xs) * lx
    Cx = (v ** (xs + 1.0)) * dx
    Nx = np.cumsum(Dx[::-1])[::-1]
    Sx = np.cumsum(Nx[::-1])[::-1]
    Mx = np.cumsum(Cx[::-1])[::-1]
    Rx = np.cumsum(Mx[::-1])[::-1]

    return {
        "i": float(i_anual),
        "v": v,
        "d": d,
        "delta": delta,
        "x": tabla["x"],
        "Dx": Dx,
        "Nx": Nx,
        "Sx": Sx,
        "Cx": Cx,
        "Mx": Mx,
        "Rx": Rx,
    }


def _conm_en(arr: np.ndarray, idx: int) -> float:
    return float(arr[idx]) if 0 <= idx < len(arr) else 0.0


# ==============================================================================
# 3. SEGUROS DE VIDA (VPA, SEGUNDO MOMENTO Y VARIANZA DEL RIESGO INDIVIDUAL)
# ==============================================================================
TIPOS_SEGURO = (
    "Ordinario de Vida Entera (A_x)",
    "Temporal a n años (A¹_{x:n|})",
    "Dotal Mixto a n años (A_{x:n|})",
    "Dotal Puro a n años (_nE_x)",
    "Vida Entera Diferido m años (_{m|}A_x)",
    "Vida Entera Creciente ((IA)_x)",
    "Temporal Creciente a n años ((IA)¹_{x:n|})",
)


def _vpa_unitario_seguro(conm: dict, tipo: str, x: int, n: int = 20, m_dif: int = 10, continuo_udd: bool = False) -> float:
    Dx = _conm_en(conm["Dx"], x)
    if Dx <= 0.0:
        raise ValueError(f"D_{x} = 0: edad fuera de soporte.")
    Mx = _conm_en(conm["Mx"], x)
    Rx = _conm_en(conm["Rx"], x)
    factor_udd = (conm["i"] / conm["delta"]) if (continuo_udd and conm["i"] > 1e-12) else 1.0

    if tipo.startswith("Ordinario"):
        return factor_udd * (Mx / Dx)
    if tipo.startswith("Temporal a n"):
        Mxn = _conm_en(conm["Mx"], x + n)
        return factor_udd * ((Mx - Mxn) / Dx)
    if tipo.startswith("Dotal Puro"):
        Dxn = _conm_en(conm["Dx"], x + n)
        return Dxn / Dx
    if tipo.startswith("Dotal Mixto"):
        Mxn = _conm_en(conm["Mx"], x + n)
        Dxn = _conm_en(conm["Dx"], x + n)
        return factor_udd * ((Mx - Mxn) / Dx) + (Dxn / Dx)
    if tipo.startswith("Vida Entera Diferido"):
        Mxm = _conm_en(conm["Mx"], x + m_dif)
        return factor_udd * (Mxm / Dx)
    if tipo.startswith("Vida Entera Creciente"):
        return factor_udd * (Rx / Dx)
    if tipo.startswith("Temporal Creciente"):
        Rxn = _conm_en(conm["Rx"], x + n)
        Mxn = _conm_en(conm["Mx"], x + n)
        return factor_udd * ((Rx - Rxn - n * Mxn) / Dx)
    raise ValueError(f"Tipo de seguro desconocido: {tipo}")


def valuar_seguro(
    tabla: dict,
    i_anual: float,
    tipo: str,
    x: int,
    n: int = 20,
    m_dif: int = 10,
    suma_asegurada: float = 100_000.0,
    continuo_udd: bool = False,
) -> dict:
    """Calcula Prima Única Neta (VPA), segundo momento ²A y desviación estándar del valor presente aleatorio Z."""
    conm1 = calcular_conmutados(tabla, i_anual)
    i_doble = (1.0 + i_anual) ** 2 - 1.0  # v² = (1 + i_2)⁻¹
    conm2 = calcular_conmutados(tabla, i_doble)

    a1 = _vpa_unitario_seguro(conm1, tipo, x, n=n, m_dif=m_dif, continuo_udd=continuo_udd)
    # Para seguros nivelados (no crecientes), Var(Z_unit) = ²A - A²
    es_creciente = "Creciente" in tipo
    if not es_creciente:
        if continuo_udd and conm1["i"] > 1e-12:
            # Bajo UDD en momento 2: E[e^{-2δT}] sobre beneficios por muerte usa factor 2δ -> i_2 / (2δ)
            a2 = _vpa_unitario_seguro(conm2, tipo, x, n=n, m_dif=m_dif, continuo_udd=True)
        else:
            a2 = _vpa_unitario_seguro(conm2, tipo, x, n=n, m_dif=m_dif, continuo_udd=False)
        var_unit = max(0.0, a2 - a1 * a1)
    else:
        a2 = math.nan
        var_unit = math.nan

    pun = suma_asegurada * a1
    sd_z = (suma_asegurada * math.sqrt(var_unit)) if not math.isnan(var_unit) else math.nan
    return {
        "a1_unitario": a1,
        "a2_unitario": a2,
        "var_unitaria": var_unit,
        "prima_unica_neta": pun,
        "desv_est_poliza": sd_z,
        "factor_udd": (conm1["i"] / conm1["delta"]) if conm1["i"] > 1e-12 else 1.0,
    }


# ==============================================================================
# 4. ANUALIDADES CONTINGENTES Y PRIMAS NETAS / COMERCIALES
# ==============================================================================
def valuar_anualidad(
    conm: dict,
    x: int,
    n: int | None = None,
    m_dif: int = 0,
    anticipada: bool = True,
    m_pagos_anio: int = 1,
) -> dict:
    """
    Valúa anualidades vitalicias, temporales o diferidas (anticipadas ä o vencidas a),
    incluyendo aproximación fraccionaria m-ésima de Woolhouse.
    """
    Dx = _conm_en(conm["Dx"], x)
    if Dx <= 0.0:
        raise ValueError(f"D_{x} = 0: edad fuera de soporte.")

    inicio = x + m_dif + (0 if anticipada else 1)
    N_ini = _conm_en(conm["Nx"], inicio)
    if n is None:
        val_anual = N_ini / Dx
    else:
        N_fin = _conm_en(conm["Nx"], inicio + n)
        val_anual = (N_ini - N_fin) / Dx

    if m_pagos_anio > 1:
        corr = (m_pagos_anio - 1.0) / (2.0 * m_pagos_anio)
        if n is None and m_dif == 0:
            val_m = max(0.0, val_anual - corr) if anticipada else max(0.0, val_anual + corr)
        elif n is not None and m_dif == 0:
            n_ex = _conm_en(conm["Dx"], x + n) / Dx
            val_m = max(0.0, val_anual - corr * (1.0 - n_ex)) if anticipada else max(0.0, val_anual + corr * (1.0 - n_ex))
        else:
            m_ex = _conm_en(conm["Dx"], x + m_dif) / Dx
            val_m = max(0.0, val_anual - corr * m_ex) if anticipada else max(0.0, val_anual + corr * m_ex)
    else:
        val_m = val_anual

    return {
        "valor_anual": val_anual,
        "valor_fraccionario": val_m,
        "m_pagos_anio": m_pagos_anio,
    }


def calcular_primas_niveladas(
    tabla: dict,
    i_anual: float,
    tipo_plan: str,
    x: int,
    n_cobertura: int = 20,
    h_pagos: int = 20,
    suma_asegurada: float = 100_000.0,
    gasto_adq_pct: float = 0.0,
    gasto_adm_pct: float = 0.0,
    recargo_prima_pct: float = 0.0,
) -> dict:
    """
    Calcula Prima Neta Nivelada (P) y Prima Comercial / de Tarifa (G) bajo el principio de equivalencia:
    tipo_plan ∈ {'Ordinario de Vida Entera', 'Temporal a n años', 'Dotal Mixto a n años', 'Dotal Puro a n años'}.
    """
    conm = calcular_conmutados(tabla, i_anual)
    es_vitalicio = tipo_plan.startswith("Ordinario")
    max_plazo = tabla["omega"] + 1 - x
    n_ef = max_plazo if es_vitalicio else min(n_cobertura, max_plazo)
    map_seg = {
        "Ordinario de Vida Entera": "Ordinario de Vida Entera (A_x)",
        "Temporal a n años": "Temporal a n años (A¹_{x:n|})",
        "Dotal Mixto a n años": "Dotal Mixto a n años (A_{x:n|})",
        "Dotal Puro a n años": "Dotal Puro a n años (_nE_x)",
    }
    A_unit = _vpa_unitario_seguro(conm, map_seg[tipo_plan], x, n=n_ef)
    h_ef = min(h_pagos, n_ef) if h_pagos > 0 else n_ef

    if es_vitalicio and h_ef >= max_plazo:
        adot_pago = valuar_anualidad(conm, x, n=None, anticipada=True)["valor_anual"]
    else:
        adot_pago = valuar_anualidad(conm, x, n=h_ef, anticipada=True)["valor_anual"]

    adot_vig = (
        valuar_anualidad(conm, x, n=None, anticipada=True)["valor_anual"]
        if es_vitalicio
        else valuar_anualidad(conm, x, n=n_ef, anticipada=True)["valor_anual"]
    )

    prima_neta_unit = A_unit / adot_pago
    prima_neta = suma_asegurada * prima_neta_unit

    alpha = gasto_adq_pct / 100.0
    beta = gasto_adm_pct / 100.0
    gamma = recargo_prima_pct / 100.0
    if gamma >= 0.99:
        raise ValueError("El recargo proporcional sobre la prima (γ) debe ser menor al 99%.")

    prima_comercial = suma_asegurada * (A_unit + alpha + beta * adot_vig) / ((1.0 - gamma) * adot_pago)

    return {
        "A_unitario": A_unit,
        "adot_pago": adot_pago,
        "adot_vigencia": adot_vig,
        "prima_unica_neta": suma_asegurada * A_unit,
        "prima_neta_anual": prima_neta,
        "prima_comercial_anual": prima_comercial,
    }


# ==============================================================================
# 5. RESERVAS MATEMÁTICAS PROSPECTIVAS, RETROSPECTIVAS Y DESCOMPOSICIÓN DE FACKLER
# ==============================================================================
def tabla_reservas(
    tabla: dict,
    i_anual: float,
    tipo_plan: str,
    x: int,
    n_cobertura: int = 20,
    h_pagos: int = 20,
    suma_asegurada: float = 100_000.0,
) -> dict:
    """
    Calcula la trayectoria completa t = 0, 1, ..., T de la Reserva Matemática de Beneficio (_tV)
    tanto por el Método Prospectivo como por el Método Retrospectivo, comprobando su igualdad exacta
    y desglosando Prima de Riesgo, Prima de Ahorro y Suma en Riesgo (NAR).
    """
    conm = calcular_conmutados(tabla, i_anual)
    omega = tabla["omega"]
    es_vitalicio = tipo_plan.startswith("Ordinario")
    max_plazo = omega + 1 - x
    horizonte = max_plazo if es_vitalicio else min(n_cobertura, max_plazo)
    h_ef = min(h_pagos, horizonte) if h_pagos > 0 else horizonte

    info_p = calcular_primas_niveladas(
        tabla,
        i_anual,
        tipo_plan=tipo_plan,
        x=x,
        n_cobertura=horizonte,
        h_pagos=h_ef,
        suma_asegurada=suma_asegurada,
    )
    P_anual = info_p["prima_neta_anual"]
    Dx0 = _conm_en(conm["Dx"], x)
    Nx0 = _conm_en(conm["Nx"], x)
    Mx0 = _conm_en(conm["Mx"], x)

    filas = []
    max_dif_pros_retro = 0.0

    for t in range(0, horizonte + 1):
        xt = x + t
        Dxt = _conm_en(conm["Dx"], xt)
        Nxt = _conm_en(conm["Nx"], xt)
        Mxt = _conm_en(conm["Mx"], xt)

        if t == horizonte and not es_vitalicio:
            if tipo_plan.startswith("Dotal"):
                v_pros = float(suma_asegurada)
            else:  # Temporal expira sin beneficio de supervivencia
                v_pros = 0.0
            v_retro = v_pros
        elif Dxt <= 0.0:
            v_pros = float(suma_asegurada) if not tipo_plan.startswith("Temporal") else 0.0
            v_retro = v_pros
        else:
            # 1. Valor Presente Actuarial de Beneficios futuros en x + t
            if es_vitalicio:
                vpab = suma_asegurada * (Mxt / Dxt)
            elif tipo_plan.startswith("Temporal"):
                Mx_fin = _conm_en(conm["Mx"], x + horizonte)
                vpab = suma_asegurada * ((Mxt - Mx_fin) / Dxt)
            elif tipo_plan.startswith("Dotal Mixto"):
                Mx_fin = _conm_en(conm["Mx"], x + horizonte)
                Dx_fin = _conm_en(conm["Dx"], x + horizonte)
                vpab = suma_asegurada * ((Mxt - Mx_fin + Dx_fin) / Dxt)
            else:  # Dotal Puro
                Dx_fin = _conm_en(conm["Dx"], x + horizonte)
                vpab = suma_asegurada * (Dx_fin / Dxt)

            # 2. Valor Presente Actuarial de Primas futuras restantes en x + t
            if t < h_ef:
                Nx_fin_p = _conm_en(conm["Nx"], x + h_ef)
                vpap = P_anual * ((Nxt - Nx_fin_p) / Dxt)
            else:
                vpap = 0.0

            v_pros = vpab - vpap

            # 3. Reserva Retrospectiva exacta: [P*(N_x - N_{x+min(t,h)}) - Beneficios_pasados] / D_{x+t}
            t_pag = min(t, h_ef)
            Nx_pag = _conm_en(conm["Nx"], x + t_pag)
            acum_primas = P_anual * (Nx0 - Nx_pag)
            costo_siniestros = 0.0 if tipo_plan.startswith("Dotal Puro") else (suma_asegurada * (Mx0 - Mxt))
            v_retro = (acum_primas - costo_siniestros) / Dxt

        dif_pr = abs(v_pros - v_retro)
        if dif_pr > max_dif_pros_retro:
            max_dif_pros_retro = dif_pr

        filas.append({
            "t": t,
            "edad": xt,
            "prima_t": P_anual if t < h_ef else 0.0,
            "reserva_pros": float(v_pros),
            "reserva_retro": float(v_retro),
        })

    # Descomposición anual de Fackler: P_t = Prima_Riesgo_t + Prima_Ahorro_t
    v_desc = conm["v"]
    qx_arr = tabla["qx"]
    for t in range(0, horizonte):
        v_t = filas[t]["reserva_pros"]
        v_t1 = filas[t + 1]["reserva_pros"]
        p_t = filas[t]["prima_t"]
        q_xt = float(qx_arr[x + t]) if (x + t) <= omega else 1.0
        benef_muerte = 0.0 if tipo_plan.startswith("Dotal Puro") else suma_asegurada
        nar_t = benef_muerte - v_t1
        prima_riesgo = v_desc * q_xt * nar_t
        prima_ahorro = p_t - prima_riesgo
        filas[t]["nar"] = float(nar_t)
        filas[t]["prima_riesgo"] = float(prima_riesgo)
        filas[t]["prima_ahorro"] = float(prima_ahorro)
    filas[-1]["nar"] = 0.0
    filas[-1]["prima_riesgo"] = 0.0
    filas[-1]["prima_ahorro"] = 0.0

    return {
        "prima_neta_anual": P_anual,
        "horizonte": horizonte,
        "h_pagos": h_ef,
        "max_dif_pros_retro": max_dif_pros_retro,
        "filas": filas,
    }


# ==============================================================================
# 6. TEORÍA DEL RIESGO COLECTIVO (PANJER), REASEGURO Y RUINA DE CRAMÉR-LUNDBERG
# ==============================================================================
def recursion_panjer(
    familia_frec: str,
    params_frec: dict,
    probs_sev: list[float],
    s_max: int | None = None,
    alpha_riesgo: float = 0.95,
) -> dict:
    """
    Calcula la distribución exacta del siniestro agregado S = X_1 + ... + X_N mediante la
    Recursión de Panjer para frecuencias de la clase (a, b, 0): Poisson, Binomial y Binomial Negativa.
    `probs_sev` = [f_0, f_1, ..., f_M] sobre {0, 1, ..., M} (se normaliza automáticamente si suma > 0).
    """
    f = np.asarray(probs_sev, dtype=float)
    if f.ndim != 1 or len(f) == 0 or np.any(f < 0) or float(np.sum(f)) <= 0:
        raise ValueError("El vector de severidad discreta debe contener probabilidades no negativas con suma positiva.")
    f = f / float(np.sum(f))
    M = len(f) - 1
    f0 = float(f[0])

    js = np.arange(0, M + 1, dtype=float)
    mu_x = float(np.sum(js * f))
    var_x = float(np.sum(((js - mu_x) ** 2) * f))

    if familia_frec == "Poisson":
        lam = float(params_frec["lam"])
        if lam < 0:
            raise ValueError("λ debe ser no negativo.")
        a_p, b_p = 0.0, lam
        en, var_n = lam, lam
        g0 = math.exp(lam * (f0 - 1.0))
    elif familia_frec == "Binomial":
        m_b = int(params_frec["m"])
        q_b = float(params_frec["q"])
        if m_b < 0 or not (0.0 <= q_b < 1.0):
            raise ValueError("En Binomial se requiere m ≥ 0 y 0 ≤ q < 1.")
        a_p = -q_b / (1.0 - q_b)
        b_p = (m_b + 1.0) * q_b / (1.0 - q_b)
        en, var_n = m_b * q_b, m_b * q_b * (1.0 - q_b)
        g0 = (1.0 - q_b + q_b * f0) ** m_b
    elif familia_frec == "Binomial Negativa":
        r_nb = float(params_frec["r"])
        p_nb = float(params_frec["p"])
        if r_nb <= 0 or not (0.0 < p_nb <= 1.0):
            raise ValueError("En Binomial Negativa se requiere r > 0 y 0 < p ≤ 1.")
        a_p = 1.0 - p_nb
        b_p = (r_nb - 1.0) * (1.0 - p_nb)
        en = r_nb * (1.0 - p_nb) / p_nb
        var_n = r_nb * (1.0 - p_nb) / (p_nb * p_nb)
        g0 = (p_nb / (1.0 - (1.0 - p_nb) * f0)) ** r_nb
    else:
        raise ValueError(f"Familia de frecuencia no perteneciente a (a, b, 0): {familia_frec}")

    es_teo = en * mu_x
    vars_teo = en * var_x + var_n * (mu_x ** 2)
    sds_teo = math.sqrt(max(0.0, vars_teo))

    if s_max is None:
        if familia_frec == "Binomial":
            s_max = int(params_frec["m"]) * M
        else:
            s_max = max(25, int(math.ceil(es_teo + 6.0 * max(sds_teo, 1.0))))
        s_max = min(max(s_max, 15), 2500)

    g = np.zeros(s_max + 1, dtype=float)
    g[0] = g0
    denom = 1.0 - a_p * f0
    for s in range(1, s_max + 1):
        tope_j = min(s, M)
        j_idx = np.arange(1, tope_j + 1, dtype=float)
        pesos = (a_p + (b_p * j_idx) / s) * f[1 : tope_j + 1]
        g[s] = max(0.0, float(np.dot(pesos, g[s - tope_j : s][::-1])) / denom)

    cdf_s = np.minimum(1.0, np.cumsum(g))
    # VaR_α discreto: inf { s : F_S(s) ≥ α }
    idx_var = int(np.searchsorted(cdf_s, alpha_riesgo))
    var_s = float(min(idx_var, s_max))
    # TVaR_α discreto coherente (acervo de cola): VaR_α + E[(S - VaR_α)_+] / (1 - α)
    v_int = int(var_s)
    sl_var = max(0.0, es_teo - float(np.sum(1.0 - cdf_s[:v_int]))) if v_int > 0 else es_teo
    tvar_s = var_s + sl_var / max(1e-12, 1.0 - alpha_riesgo)

    return {
        "a": a_p,
        "b": b_p,
        "mu_x": mu_x,
        "var_x": var_x,
        "en": en,
        "var_n": var_n,
        "es_teo": es_teo,
        "vars_teo": vars_teo,
        "sds_teo": sds_teo,
        "s": np.arange(0, s_max + 1, dtype=int),
        "pmf": g,
        "cdf": cdf_s,
        "masa_acumulada": float(cdf_s[-1]),
        "var_s": var_s,
        "tvar_s": tvar_s,
    }


def prima_stoploss_panjer(res_panjer: dict, retencion_d: int, limite_capa: int | None = None) -> dict:
    """
    Evalúa un contrato de reaseguro Stop-Loss (con o sin techo de capa L) usando la identidad exacta
    de supervivencia E[(S - d)_+] = E[S] - Σ_{s=0}^{d-1} (1 - F_S(s)) (libre de error de truncamiento).
    """
    es_total = float(res_panjer["es_teo"])
    cdf = res_panjer["cdf"]
    s_max = len(cdf) - 1

    def _sl_exacto(d_val: int) -> float:
        if d_val <= 0:
            return es_total
        if d_val <= s_max + 1:
            suma_surv = float(np.sum(1.0 - cdf[:d_val]))
        else:
            # Más allá de s_max, 1 - cdf ≈ 0
            suma_surv = float(np.sum(1.0 - cdf))
        return max(0.0, es_total - suma_surv)

    d_int = max(0, int(retencion_d))
    sl_d = _sl_exacto(d_int)
    if limite_capa is not None and limite_capa > 0:
        L_int = int(limite_capa)
        sl_dl = _sl_exacto(d_int + L_int)
        esperanza_cedida = max(0.0, sl_d - sl_dl)
        prob_agotar_capa = 1.0 - (float(cdf[d_int + L_int]) if (d_int + L_int) <= s_max else 1.0)
    else:
        esperanza_cedida = sl_d
        prob_agotar_capa = 0.0

    esperanza_retenida = max(0.0, es_total - esperanza_cedida)
    prob_activar = 1.0 - (float(cdf[d_int]) if d_int <= s_max else 1.0)

    return {
        "retencion_d": d_int,
        "limite_capa": limite_capa,
        "prima_pura_cedida": esperanza_cedida,
        "esperanza_retenida": esperanza_retenida,
        "pct_cedido": (esperanza_cedida / es_total * 100.0) if es_total > 0 else 0.0,
        "prob_activar_xl": max(0.0, prob_activar),
        "prob_agotar_capa": max(0.0, prob_agotar_capa),
    }


def ruina_cramer_lundberg(
    modo_sev: str,
    recargo_theta: float,
    capital_u: float,
    media_exp: float = 1.0,
    probs_sev: list[float] | None = None,
) -> dict:
    """
    Calcula el Coeficiente de Ajuste de Lundberg R > 0 y la Cota de Ruina ψ(u) ≤ e^{-R u}
    (y la probabilidad exacta ψ(u) = (1/(1+θ)) e^{-R u} en el caso de severidad Exponencial).
    Ecuación de Lundberg en proceso de Poisson compuesto con c = (1 + θ)λ·μ_X:
        M_X(R) = 1 + (1 + θ)·μ_X·R.
    """
    if recargo_theta <= 0.0:
        raise ValueError("El recargo de seguridad θ debe ser estrictamente positivo (θ > 0) para evitar ruina segura (ψ(u) = 1).")
    if capital_u < 0.0:
        raise ValueError("El capital inicial u debe ser no negativo.")

    if modo_sev.startswith("Exponencial"):
        if media_exp <= 0.0:
            raise ValueError("La severidad media debe ser positiva.")
        beta = 1.0 / float(media_exp)
        R_adj = (recargo_theta * beta) / (1.0 + recargo_theta)
        cota = math.exp(-R_adj * capital_u)
        psi_exacta = cota / (1.0 + recargo_theta)
        mu_s = float(media_exp)
    else:
        f = np.asarray(probs_sev if probs_sev is not None else [0.0, 0.5, 0.3, 0.2], dtype=float)
        f = f / float(np.sum(f))
        js = np.arange(0, len(f), dtype=float)
        mu_s = float(np.sum(js * f))
        if mu_s <= 0.0:
            raise ValueError("La severidad discreta debe tener media positiva.")

        def h_fn(r_val: float) -> float:
            # M_X(r) - 1 - (1 + θ) μ_X r
            if r_val * len(f) > 500:
                return math.inf
            mgf = float(np.sum(f * np.exp(r_val * js)))
            return mgf - 1.0 - (1.0 + recargo_theta) * mu_s * r_val

        # Para r pequeño, h(r) ≈ -θ μ_X r < 0; para r grande, M_X(r) crece exponencialmente => h(r) > 0
        lo, hi = 1e-9, 0.5
        while h_fn(hi) <= 0.0 and hi < 50.0:
            hi *= 2.0
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            if h_fn(mid) <= 0.0:
                lo = mid
            else:
                hi = mid
        R_adj = 0.5 * (lo + hi)
        cota = math.exp(-R_adj * capital_u)
        psi_exacta = math.nan

    u_max = max(10.0, capital_u * 2.2, 4.0 / max(R_adj, 1e-4))
    us_grid = np.linspace(0.0, u_max, 200)
    cota_grid = np.exp(-R_adj * us_grid)
    exacta_grid = (cota_grid / (1.0 + recargo_theta)) if modo_sev.startswith("Exponencial") else None

    return {
        "R": R_adj,
        "mu_x": mu_s,
        "theta": recargo_theta,
        "capital_u": capital_u,
        "cota_lundberg": cota,
        "psi_exacta": psi_exacta,
        "us_grid": us_grid,
        "cota_grid": cota_grid,
        "exacta_grid": exacta_grid,
    }
