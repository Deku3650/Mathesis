# probabilidad_motor.py
"""
Motor matemático puro para el Módulo 10 (Probabilidad I y II y Modelos de Pérdida Actuarial).
No depende de Streamlit ni de SciPy: implementa funciones especiales exactas (Gamma y Beta
incompletas regularizadas mediante serie y fracción continua de Lentz, cuantiles por
Newton-bisección, cuadratura de Gauss-Legendre, VaR y TVaR/Expected Shortfall).
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np


# ==============================================================================
# 1. FUNCIONES ESPECIALES DE DOBLE PRECISIÓN (SIN SCIPY)
# ==============================================================================
_EPS = 1e-14
_FPMIN = 1e-300


def phi_normal(z: float) -> float:
    """Densidad estándar φ(z) de N(0, 1)."""
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def Phi_normal(z: float) -> float:
    """Distribución acumulada estándar Φ(z) de N(0, 1)."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def inv_Phi_normal(p: float) -> float:
    """Cuantil estándar Φ⁻¹(p) (aproximación racional de Acklam + refinamiento de Halley, error < 1e-15)."""
    if p <= 0.0:
        return -math.inf
    if p >= 1.0:
        return math.inf
    a = (
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    )
    b = (
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    )
    c = (
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    )
    d = (
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    )
    plow = 0.02425
    phigh = 1.0 - plow
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    elif p <= phigh:
        q = p - 0.5
        r = q * q
        x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
            ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0
        )
    else:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    # Paso de Halley para máxima exactitud
    err = Phi_normal(x) - p
    pdf = phi_normal(x)
    if pdf > 0:
        u = err / pdf
        x -= u / (1.0 + 0.5 * x * u)
    return x


def gamma_reg_p(a: float, x: float) -> float:
    """Función Gamma incompleta inferior regularizada P(a, x) = γ(a, x) / Γ(a)."""
    if x <= 0.0:
        return 0.0
    if a <= 0.0:
        raise ValueError("El parámetro de forma 'a' debe ser positivo.")
    gln = math.lgamma(a)
    if x < a + 1.0:
        ap = a
        suma = 1.0 / a
        del_v = suma
        for _ in range(300):
            ap += 1.0
            del_v *= x / ap
            suma += del_v
            if abs(del_v) < abs(suma) * _EPS:
                break
        return min(1.0, max(0.0, suma * math.exp(-x + a * math.log(x) - gln)))
    # Fracción continua de Lentz para Q(a, x) = 1 - P(a, x)
    b = x + 1.0 - a
    c = 1.0 / _FPMIN
    d = 1.0 / max(b, _FPMIN)
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < _FPMIN:
            d = _FPMIN
        c = b + an / c
        if abs(c) < _FPMIN:
            c = _FPMIN
        d = 1.0 / d
        del_v = d * c
        h *= del_v
        if abs(del_v - 1.0) < _EPS:
            break
    q_val = math.exp(-x + a * math.log(x) - gln) * h
    return min(1.0, max(0.0, 1.0 - q_val))


def _betacf(a: float, b: float, x: float) -> float:
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < _FPMIN:
        d = _FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < _FPMIN:
            d = _FPMIN
        c = 1.0 + aa / c
        if abs(c) < _FPMIN:
            c = _FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < _FPMIN:
            d = _FPMIN
        c = 1.0 + aa / c
        if abs(c) < _FPMIN:
            c = _FPMIN
        d = 1.0 / d
        del_v = d * c
        h *= del_v
        if abs(del_v - 1.0) < _EPS:
            break
    return h


def beta_reg_i(x: float, a: float, b: float) -> float:
    """Función Beta incompleta regularizada I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    bt = math.exp(a * math.log(x) + b * math.log(1.0 - x) - lbeta)
    if x < (a + 1.0) / (a + b + 2.0):
        return min(1.0, max(0.0, bt * _betacf(a, b, x) / a))
    return min(1.0, max(0.0, 1.0 - bt * _betacf(b, a, 1.0 - x) / b))


def cuantil_monotono(
    cdf_fn: Callable[[float], float],
    p: float,
    lo_init: float,
    hi_init: float,
    cota_min: float = -math.inf,
    cota_max: float = math.inf,
    tol: float = 1e-10,
) -> float:
    """Inversión numérica garantizada de cualquier CDF continua estrictamente creciente."""
    if p <= 0.0:
        return cota_min
    if p >= 1.0:
        return cota_max
    lo = max(cota_min if math.isfinite(cota_min) else lo_init, lo_init)
    hi = min(cota_max if math.isfinite(cota_max) else hi_init, hi_init)
    paso = max(1.0, abs(hi - lo))
    for _ in range(80):
        if cdf_fn(lo) <= p:
            break
        if math.isfinite(cota_min) and abs(lo - cota_min) < 1e-15:
            break
        hi = lo
        lo = max(cota_min, lo - paso) if math.isfinite(cota_min) else (lo - paso)
        paso *= 2.0
    paso = max(1.0, abs(hi - lo))
    for _ in range(80):
        if cdf_fn(hi) >= p:
            break
        if math.isfinite(cota_max) and abs(hi - cota_max) < 1e-15:
            break
        lo = hi
        hi = min(cota_max, hi + paso) if math.isfinite(cota_max) else (hi + paso)
        paso *= 2.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if hi - lo <= tol * (1.0 + abs(mid)):
            return mid
        if cdf_fn(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _log_choose(n: int, k: int) -> float:
    if k < 0 or k > n:
        return -math.inf
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


# ==============================================================================
# 2. CATÁLOGO DE DISTRIBUCIONES DISCRETAS
# ==============================================================================
def evaluar_discreta(familia: str, params: dict) -> dict:
    """
    Devuelve diccionario completo con:
    pmf(k), cdf(k), soporte (k_min, k_max_graf), media, varianza, asimetria,
    curtosis_exc, formula_pmf_ltx, mgf_ltx.
    """
    if familia == "Bernoulli":
        p = float(params["p"])
        q = 1.0 - p
        pmf = lambda k: (p if k == 1 else (q if k == 0 else 0.0))
        ks = [0, 1]
        media = p
        var = p * q
        asim = (q - p) / math.sqrt(var) if var > 0 else 0.0
        curt = (1.0 - 6.0 * p * q) / var if var > 0 else 0.0
        f_ltx = r"P(X=k) = p^k (1-p)^{1-k}, \quad k \in \{0, 1\}"
        mgf_ltx = r"M_X(t) = (1 - p) + p\,e^{t}"

    elif familia == "Binomial":
        n = int(params["n"])
        p = float(params["p"])
        q = 1.0 - p

        def pmf(k: int) -> float:
            if k < 0 or k > n:
                return 0.0
            if p == 0.0:
                return 1.0 if k == 0 else 0.0
            if p == 1.0:
                return 1.0 if k == n else 0.0
            return math.exp(_log_choose(n, k) + k * math.log(p) + (n - k) * math.log(q))

        ks = list(range(0, n + 1))
        media = n * p
        var = n * p * q
        asim = (q - p) / math.sqrt(var) if var > 0 else 0.0
        curt = (1.0 - 6.0 * p * q) / var if var > 0 else 0.0
        f_ltx = r"P(X=k) = \binom{n}{k} p^k (1-p)^{n-k}, \quad k = 0, 1, \dots, n"
        mgf_ltx = r"M_X(t) = \left(1 - p + p\,e^{t}\right)^n"

    elif familia == "Geométrica":
        p = float(params["p"])
        conv = params.get("convencion", "ensayos")  # "ensayos" (k>=1) o "fracasos" (k>=0)
        q = 1.0 - p
        if conv == "ensayos":
            pmf = lambda k: (p * (q ** (k - 1)) if k >= 1 else 0.0)
            k_tope = max(12, int(math.ceil(1.0 / p + 5.0 * math.sqrt(max(q, 0.01)) / p)))
            ks = list(range(1, min(k_tope, 250) + 1))
            media = 1.0 / p
            f_ltx = r"P(X=k) = (1-p)^{k-1} p, \quad k = 1, 2, 3, \dots \;\;(\text{ensayos hasta el 1.er éxito})"
            mgf_ltx = r"M_X(t) = \frac{p\,e^t}{1 - (1-p)e^t}, \quad t < -\ln(1-p)"
        else:
            pmf = lambda k: (p * (q ** k) if k >= 0 else 0.0)
            k_tope = max(12, int(math.ceil(q / p + 5.0 * math.sqrt(max(q, 0.01)) / p)))
            ks = list(range(0, min(k_tope, 250) + 1))
            media = q / p
            f_ltx = r"P(X=k) = (1-p)^{k} p, \quad k = 0, 1, 2, \dots \;\;(\text{fracasos antes del 1.er éxito})"
            mgf_ltx = r"M_X(t) = \frac{p}{1 - (1-p)e^t}, \quad t < -\ln(1-p)"
        var = q / (p * p)
        asim = (2.0 - p) / math.sqrt(q) if q > 0 else 0.0
        curt = 6.0 + (p * p) / q if q > 0 else 0.0

    elif familia == "Binomial Negativa":
        r = int(params["r"])
        p = float(params["p"])
        q = 1.0 - p

        def pmf(k: int) -> float:
            if k < 0:
                return 0.0
            if p == 1.0:
                return 1.0 if k == 0 else 0.0
            return math.exp(_log_choose(k + r - 1, k) + r * math.log(p) + k * math.log(q))

        media = r * q / p
        var = r * q / (p * p)
        k_tope = max(15, int(math.ceil(media + 5.0 * math.sqrt(max(var, 1.0)))))
        ks = list(range(0, min(k_tope, 300) + 1))
        asim = (2.0 - p) / math.sqrt(r * q) if q > 0 else 0.0
        curt = 6.0 / r + (p * p) / (r * q) if q > 0 else 0.0
        f_ltx = r"P(X=k) = \binom{k + r - 1}{k} p^r (1-p)^k, \quad k = 0, 1, 2, \dots \;\;(\text{fracasos antes del } r\text{-ésimo éxito})"
        mgf_ltx = r"M_X(t) = \left(\frac{p}{1 - (1-p)e^t}\right)^r, \quad t < -\ln(1-p)"

    elif familia == "Hipergeométrica":
        N = int(params["N"])
        K = int(params["K"])
        n = int(params["n"])
        k_lo = max(0, n - (N - K))
        k_hi = min(n, K)

        def pmf(k: int) -> float:
            if k < k_lo or k > k_hi:
                return 0.0
            return math.exp(_log_choose(K, k) + _log_choose(N - K, n - k) - _log_choose(N, n))

        ks = list(range(k_lo, k_hi + 1))
        p_h = K / N
        media = n * p_h
        var = n * p_h * (1.0 - p_h) * (N - n) / (N - 1) if N > 1 else 0.0
        asim = (
            ((N - 2 * K) * math.sqrt(N - 1) * (N - 2 * n))
            / (math.sqrt(n * K * (N - K) * (N - n)) * (N - 2))
            if (N > 2 and var > 0)
            else 0.0
        )
        curt = 0.0
        f_ltx = r"P(X=k) = \frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}, \quad \max(0, n-N+K) \le k \le \min(n, K)"
        mgf_ltx = r"M_X(t) = \sum_{k} e^{tk}\frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}} \;\;({}_2F_1\text{ hipergeométrica})"

    elif familia == "Poisson":
        lam = float(params["lam"])

        def pmf(k: int) -> float:
            if k < 0:
                return 0.0
            if lam == 0.0:
                return 1.0 if k == 0 else 0.0
            return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1))

        media = lam
        var = lam
        k_tope = max(12, int(math.ceil(lam + 5.0 * math.sqrt(max(lam, 1.0)))))
        ks = list(range(0, min(k_tope, 300) + 1))
        asim = 1.0 / math.sqrt(lam) if lam > 0 else 0.0
        curt = 1.0 / lam if lam > 0 else 0.0
        f_ltx = r"P(X=k) = \frac{e^{-\lambda}\lambda^k}{k!}, \quad k = 0, 1, 2, \dots"
        mgf_ltx = r"M_X(t) = \exp\!\left(\lambda(e^t - 1)\right)"

    else:
        raise ValueError(f"Distribución discreta desconocida: {familia}")

    def cdf(k_val: float) -> float:
        kf = int(math.floor(k_val))
        if kf < ks[0]:
            return 0.0
        # Sumar desde el mínimo teórico (0 o 1)
        k_start = 1 if (familia == "Geométrica" and params.get("convencion", "ensayos") == "ensayos") else 0
        if kf > 2000:
            return 1.0
        return min(1.0, sum(pmf(j) for j in range(k_start, kf + 1)))

    return {
        "pmf": pmf,
        "cdf": cdf,
        "ks": ks,
        "media": media,
        "varianza": var,
        "desv": math.sqrt(max(0.0, var)),
        "asimetria": asim,
        "curtosis_exc": curt,
        "formula_ltx": f_ltx,
        "mgf_ltx": mgf_ltx,
    }


# ==============================================================================
# 3. CATÁLOGO DE DISTRIBUCIONES CONTINUAS Y DE PÉRDIDA ACTUARIAL
# ==============================================================================
# Nodos de Gauss-Legendre de 24 puntos en [-1, 1] para TVaR general
_GL_X, _GL_W = np.polynomial.legendre.leggauss(24)


def _integrar_gl(fn: Callable[[float], float], a: float, b: float) -> float:
    mid = 0.5 * (a + b)
    half = 0.5 * (b - a)
    return float(half * sum(w * fn(mid + half * x) for x, w in zip(_GL_X, _GL_W)))


def evaluar_continua(familia: str, params: dict) -> dict:
    """
    Devuelve diccionario con:
    pdf(x), cdf(x), ppf(p), tvar(alpha), rango_graf (x_lo, x_hi),
    media, varianza, formula_ltx, mgf_ltx.
    """
    tvar_cerrado: Callable[[float], float] | None = None

    if familia == "Uniforme":
        a = float(params["a"])
        b = float(params["b"])
        w = b - a
        pdf = lambda x: (1.0 / w if a <= x <= b else 0.0)
        cdf = lambda x: (0.0 if x <= a else (1.0 if x >= b else (x - a) / w))
        ppf = lambda p: a + p * w
        tvar_cerrado = lambda alpha: a + 0.5 * (1.0 + alpha) * w
        media = 0.5 * (a + b)
        var = (w * w) / 12.0
        rango = (a - 0.15 * w, b + 0.15 * w)
        f_ltx = r"f(x) = \frac{1}{b - a}\,\mathbf{1}_{[a, b]}(x)"
        mgf_ltx = r"M_X(t) = \frac{e^{tb} - e^{ta}}{t(b - a)} \;\;(t \neq 0), \quad M_X(0)=1"

    elif familia == "Exponencial":
        lam = float(params["lam"])
        pdf = lambda x: (lam * math.exp(-lam * x) if x >= 0.0 else 0.0)
        cdf = lambda x: (1.0 - math.exp(-lam * x) if x >= 0.0 else 0.0)
        ppf = lambda p: (-math.log(1.0 - p) / lam if 0.0 <= p < 1.0 else (math.inf if p >= 1.0 else 0.0))
        tvar_cerrado = lambda alpha: ppf(alpha) + 1.0 / lam
        media = 1.0 / lam
        var = 1.0 / (lam * lam)
        rango = (0.0, ppf(0.995))
        f_ltx = r"f(x) = \lambda e^{-\lambda x}\,\mathbf{1}_{[0, \infty)}(x)"
        mgf_ltx = r"M_X(t) = \frac{\lambda}{\lambda - t}, \quad t < \lambda"

    elif familia == "Normal":
        mu = float(params["mu"])
        sig = float(params["sigma"])
        pdf = lambda x: phi_normal((x - mu) / sig) / sig
        cdf = lambda x: Phi_normal((x - mu) / sig)
        ppf = lambda p: mu + sig * inv_Phi_normal(p)
        tvar_cerrado = lambda alpha: mu + sig * phi_normal(inv_Phi_normal(alpha)) / (1.0 - alpha)
        media = mu
        var = sig * sig
        rango = (mu - 4.0 * sig, mu + 4.0 * sig)
        f_ltx = r"f(x) = \frac{1}{\sigma\sqrt{2\pi}}\exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right)"
        mgf_ltx = r"M_X(t) = \exp\!\left(\mu t + \frac{1}{2}\sigma^2 t^2\right)"

    elif familia == "Log-Normal":
        mu = float(params["mu"])
        sig = float(params["sigma"])
        pdf = lambda x: (phi_normal((math.log(x) - mu) / sig) / (x * sig) if x > 0.0 else 0.0)
        cdf = lambda x: (Phi_normal((math.log(x) - mu) / sig) if x > 0.0 else 0.0)
        ppf = lambda p: (math.exp(mu + sig * inv_Phi_normal(p)) if p > 0.0 else 0.0)
        media = math.exp(mu + 0.5 * sig * sig)
        var = (math.exp(sig * sig) - 1.0) * math.exp(2.0 * mu + sig * sig)
        tvar_cerrado = lambda alpha: media * (1.0 - Phi_normal(inv_Phi_normal(alpha) - sig)) / (1.0 - alpha)
        rango = (0.0, ppf(0.985))
        f_ltx = r"f(x) = \frac{1}{x\sigma\sqrt{2\pi}}\exp\!\left(-\frac{(\ln x - \mu)^2}{2\sigma^2}\right), \quad x > 0"
        mgf_ltx = r"\mathbb{E}[X^k] = \exp\!\left(k\mu + \frac{1}{2}k^2\sigma^2\right) \;\;(\text{la FGM no converge para } t > 0)"

    elif familia == "Gamma":
        alpha_g = float(params["alpha"])
        beta_g = float(params["beta"])  # tasa β > 0: E[X] = α/β
        lg_a = math.lgamma(alpha_g)
        pdf = lambda x: (
            math.exp(alpha_g * math.log(beta_g) - lg_a + (alpha_g - 1.0) * math.log(x) - beta_g * x)
            if x > 0.0
            else (beta_g if (x == 0.0 and abs(alpha_g - 1.0) < 1e-12) else 0.0)
        )
        cdf = lambda x: (gamma_reg_p(alpha_g, beta_g * x) if x > 0.0 else 0.0)
        media = alpha_g / beta_g
        var = alpha_g / (beta_g * beta_g)
        ppf = lambda p: cuantil_monotono(cdf, p, max(1e-6, media * 0.2), media + 3.0 * math.sqrt(var), cota_min=0.0)
        # E[X · 1_{X > q}] = (α/β) · (1 - P(α+1, β·q))
        tvar_cerrado = lambda a_p: (media * (1.0 - gamma_reg_p(alpha_g + 1.0, beta_g * ppf(a_p)))) / (1.0 - a_p)
        rango = (0.0, ppf(0.993))
        f_ltx = r"f(x) = \frac{\beta^\alpha}{\Gamma(\alpha)} x^{\alpha - 1} e^{-\beta x}, \quad x > 0 \;\;(\beta = \text{tasa})"
        mgf_ltx = r"M_X(t) = \left(\frac{\beta}{\beta - t}\right)^{\alpha}, \quad t < \beta"

    elif familia == "Weibull":
        k_w = float(params["k"])
        lam = float(params["lam"])
        pdf = lambda x: (
            (k_w / lam) * ((x / lam) ** (k_w - 1.0)) * math.exp(-((x / lam) ** k_w))
            if x > 0.0
            else (1.0 / lam if (x == 0.0 and abs(k_w - 1.0) < 1e-12) else 0.0)
        )
        cdf = lambda x: (1.0 - math.exp(-((x / lam) ** k_w)) if x >= 0.0 else 0.0)
        ppf = lambda p: (lam * ((-math.log(1.0 - p)) ** (1.0 / k_w)) if 0.0 <= p < 1.0 else (math.inf if p >= 1.0 else 0.0))
        g1 = math.gamma(1.0 + 1.0 / k_w)
        g2 = math.gamma(1.0 + 2.0 / k_w)
        media = lam * g1
        var = (lam * lam) * (g2 - g1 * g1)
        tvar_cerrado = lambda a_p: (lam * g1 * (1.0 - gamma_reg_p(1.0 + 1.0 / k_w, -math.log(1.0 - a_p)))) / (1.0 - a_p)
        rango = (0.0, ppf(0.993))
        f_ltx = r"f(x) = \frac{k}{\lambda}\left(\frac{x}{\lambda}\right)^{k-1} \exp\!\left(-\left(\frac{x}{\lambda}\right)^k\right), \quad x \ge 0"
        mgf_ltx = r"\mathbb{E}[X^n] = \lambda^n\,\Gamma\!\left(1 + \frac{n}{k}\right)"

    elif familia == "Pareto":
        alpha_p = float(params["alpha"])
        xm = float(params["xm"])
        pdf = lambda x: (alpha_p * (xm ** alpha_p) / (x ** (alpha_p + 1.0)) if x >= xm else 0.0)
        cdf = lambda x: (1.0 - ((xm / x) ** alpha_p) if x >= xm else 0.0)
        ppf = lambda p: (xm * ((1.0 - p) ** (-1.0 / alpha_p)) if 0.0 <= p < 1.0 else math.inf)
        media = (alpha_p * xm / (alpha_p - 1.0)) if alpha_p > 1.0 else math.inf
        var = ((xm * xm * alpha_p) / (((alpha_p - 1.0) ** 2) * (alpha_p - 2.0))) if alpha_p > 2.0 else math.inf
        tvar_cerrado = lambda a_p: (ppf(a_p) * alpha_p / (alpha_p - 1.0)) if alpha_p > 1.0 else math.inf
        rango = (xm * 0.85, min(ppf(0.96), xm * 12.0))
        f_ltx = r"f(x) = \frac{\alpha\,x_m^{\alpha}}{x^{\alpha + 1}}, \quad x \ge x_m > 0 \;\;(\text{cola pesada actuarial})"
        mgf_ltx = r"\mathbb{E}[X] = \frac{\alpha x_m}{\alpha - 1}\;(\alpha > 1), \quad \operatorname{TVaR}_p(X) = \frac{\alpha}{\alpha - 1}\operatorname{VaR}_p(X)"

    elif familia == "Beta":
        a_b = float(params["alpha"])
        b_b = float(params["beta"])
        lbeta = math.lgamma(a_b) + math.lgamma(b_b) - math.lgamma(a_b + b_b)
        pdf = lambda x: (
            math.exp((a_b - 1.0) * math.log(x) + (b_b - 1.0) * math.log(1.0 - x) - lbeta)
            if 0.0 < x < 1.0
            else 0.0
        )
        cdf = lambda x: beta_reg_i(x, a_b, b_b)
        media = a_b / (a_b + b_b)
        var = (a_b * b_b) / (((a_b + b_b) ** 2) * (a_b + b_b + 1.0))
        ppf = lambda p: cuantil_monotono(cdf, p, 0.05, 0.95, cota_min=0.0, cota_max=1.0)
        tvar_cerrado = lambda a_p: (media * (1.0 - beta_reg_i(ppf(a_p), a_b + 1.0, b_b))) / (1.0 - a_p)
        rango = (0.0, 1.0)
        f_ltx = r"f(x) = \frac{\Gamma(\alpha+\beta)}{\Gamma(\alpha)\Gamma(\beta)}\,x^{\alpha-1}(1-x)^{\beta-1}, \quad x \in (0, 1)"
        mgf_ltx = r"\mathbb{E}[X^k] = \prod_{r=0}^{k-1}\frac{\alpha + r}{\alpha + \beta + r}"

    elif familia == "Ji-Cuadrada (χ²)":
        nu = float(params["nu"])
        half_nu = 0.5 * nu
        lg_h = math.lgamma(half_nu)
        pdf = lambda x: (
            math.exp(-half_nu * math.log(2.0) - lg_h + (half_nu - 1.0) * math.log(x) - 0.5 * x)
            if x > 0.0
            else 0.0
        )
        cdf = lambda x: (gamma_reg_p(half_nu, 0.5 * x) if x > 0.0 else 0.0)
        media = nu
        var = 2.0 * nu
        ppf = lambda p: cuantil_monotono(cdf, p, max(0.1, nu * 0.3), nu + 3.0 * math.sqrt(var), cota_min=0.0)
        tvar_cerrado = lambda a_p: (nu * (1.0 - gamma_reg_p(half_nu + 1.0, 0.5 * ppf(a_p)))) / (1.0 - a_p)
        rango = (0.0, ppf(0.993))
        f_ltx = r"f(x) = \frac{1}{2^{\nu/2}\Gamma(\nu/2)}\,x^{\nu/2 - 1} e^{-x/2}, \quad x > 0"
        mgf_ltx = r"M_X(t) = (1 - 2t)^{-\nu/2}, \quad t < \frac{1}{2}"

    elif familia == "t de Student":
        nu = float(params["nu"])
        lconst = math.lgamma(0.5 * (nu + 1.0)) - math.lgamma(0.5 * nu) - 0.5 * math.log(nu * math.pi)
        pdf = lambda x: math.exp(lconst - 0.5 * (nu + 1.0) * math.log(1.0 + (x * x) / nu))

        def cdf(x: float) -> float:
            ib = beta_reg_i(nu / (nu + x * x), 0.5 * nu, 0.5)
            return 1.0 - 0.5 * ib if x >= 0.0 else 0.5 * ib

        media = 0.0 if nu > 1.0 else math.nan
        var = (nu / (nu - 2.0)) if nu > 2.0 else (math.inf if nu > 1.0 else math.nan)
        ppf = lambda p: cuantil_monotono(cdf, p, -3.0, 3.0)
        tvar_cerrado = lambda a_p: (
            (pdf(ppf(a_p)) * (nu + ppf(a_p) ** 2) / ((nu - 1.0) * (1.0 - a_p))) if nu > 1.0 else math.inf
        )
        rango = (max(-12.0, ppf(0.005)), min(12.0, ppf(0.995)))
        f_ltx = r"f(x) = \frac{\Gamma\!\left(\frac{\nu+1}{2}\right)}{\sqrt{\nu\pi}\,\Gamma\!\left(\frac{\nu}{2}\right)}\left(1 + \frac{x^2}{\nu}\right)^{-(\nu+1)/2}"
        mgf_ltx = r"\mathbb{E}[X] = 0\;(\nu > 1), \quad \operatorname{Var}(X) = \frac{\nu}{\nu - 2}\;(\nu > 2)"

    elif familia == "F de Snedecor":
        d1 = float(params["d1"])
        d2 = float(params["d2"])
        lbeta = math.lgamma(0.5 * d1) + math.lgamma(0.5 * d2) - math.lgamma(0.5 * (d1 + d2))

        def pdf(x: float) -> float:
            if x <= 0.0:
                return 0.0
            return math.exp(
                0.5 * d1 * math.log(d1)
                + 0.5 * d2 * math.log(d2)
                + (0.5 * d1 - 1.0) * math.log(x)
                - 0.5 * (d1 + d2) * math.log(d1 * x + d2)
                - lbeta
            )

        cdf = lambda x: (beta_reg_i((d1 * x) / (d1 * x + d2), 0.5 * d1, 0.5 * d2) if x > 0.0 else 0.0)
        media = (d2 / (d2 - 2.0)) if d2 > 2.0 else math.inf
        var = (
            (2.0 * (d2 ** 2) * (d1 + d2 - 2.0)) / (d1 * ((d2 - 2.0) ** 2) * (d2 - 4.0))
            if d2 > 4.0
            else math.inf
        )
        ppf = lambda p: cuantil_monotono(cdf, p, 0.2, 4.0, cota_min=0.0)
        rango = (0.0, min(15.0, ppf(0.985)))
        f_ltx = r"f(x) = \frac{\sqrt{\frac{(d_1 x)^{d_1} d_2^{d_2}}{(d_1 x + d_2)^{d_1+d_2}}}}{x\,\mathrm{B}(d_1/2, d_2/2)}, \quad x > 0"
        mgf_ltx = r"\mathbb{E}[X] = \frac{d_2}{d_2 - 2}\;(d_2 > 2)"

    else:
        raise ValueError(f"Distribución continua desconocida: {familia}")

    def tvar_fn(alpha: float) -> float:
        if tvar_cerrado is not None:
            return tvar_cerrado(alpha)
        if not math.isfinite(media):
            return math.inf
        # Integración por cambio u en (alpha, 1): TVaR_α = (1/(1-α)) ∫_α^1 VaR_u du
        return _integrar_gl(ppf, alpha, 1.0 - 1e-7) / (1.0 - alpha)

    return {
        "pdf": pdf,
        "cdf": cdf,
        "ppf": ppf,
        "tvar": tvar_fn,
        "rango": rango,
        "media": media,
        "varianza": var,
        "desv": math.sqrt(var) if (math.isfinite(var) and var >= 0.0) else math.inf,
        "formula_ltx": f_ltx,
        "mgf_ltx": mgf_ltx,
    }


# ==============================================================================
# 4. NORMAL BIVARIADA Y SIMULACIÓN MONTE CARLO / TCL
# ==============================================================================
def normal_bivariada_info(mu_x: float, mu_y: float, sx: float, sy: float, rho: float, x0: float) -> dict:
    """Parámetros conjuntos, condicionales Y | X = x0 y matriz de covarianzas de una Normal Bivariada."""
    cov_xy = rho * sx * sy
    sigma_mat = [[sx * sx, cov_xy], [cov_xy, sy * sy]]
    det_sig = (sx * sx) * (sy * sy) * (1.0 - rho * rho)
    mu_cond = mu_y + rho * (sy / sx) * (x0 - mu_x)
    var_cond = (sy * sy) * (1.0 - rho * rho)
    return {
        "cov_xy": cov_xy,
        "sigma_mat": sigma_mat,
        "det_sigma": det_sig,
        "mu_cond": mu_cond,
        "sd_cond": math.sqrt(max(0.0, var_cond)),
        "var_cond": var_cond,
        "pendiente_reg": rho * (sy / sx),
        "ordenada_reg": mu_y - rho * (sy / sx) * mu_x,
    }


def densidad_normal_bivariada(X: np.ndarray, Y: np.ndarray, mu_x: float, mu_y: float, sx: float, sy: float, rho: float) -> np.ndarray:
    """Evalúa la densidad conjunta f(x, y) sobre mallas NumPy."""
    zx = (X - mu_x) / sx
    zy = (Y - mu_y) / sy
    un_m_r2 = max(1e-12, 1.0 - rho * rho)
    q = (zx * zx - 2.0 * rho * zx * zy + zy * zy) / un_m_r2
    norm_c = 1.0 / (2.0 * math.pi * sx * sy * math.sqrt(un_m_r2))
    return norm_c * np.exp(-0.5 * q)


def simular_tcl(poblacion: str, n_muestra: int, m_replicas: int, semilla: int = 42) -> dict:
    """
    Simula M réplicas de tamaño n para ilustrar la Ley de los Grandes Números (LGN)
    y el Teorema Central del Límite (TCL), devolviendo estadísticos y distancia KS frente a N(0, 1).
    """
    rng = np.random.default_rng(semilla)
    if poblacion.startswith("Exponencial"):
        mu_teo, sd_teo = 1.0, 1.0
        mat = rng.exponential(scale=1.0, size=(m_replicas, n_muestra))
    elif poblacion.startswith("Uniforme"):
        mu_teo, sd_teo = 0.5, 1.0 / math.sqrt(12.0)
        mat = rng.uniform(0.0, 1.0, size=(m_replicas, n_muestra))
    elif poblacion.startswith("Bernoulli"):
        p_b = 0.25
        mu_teo, sd_teo = p_b, math.sqrt(p_b * (1.0 - p_b))
        mat = (rng.random(size=(m_replicas, n_muestra)) < p_b).astype(float)
    elif poblacion.startswith("Pareto"):
        # Pareto(α=3, xm=1): E[X] = 3/2 = 1.5, Var(X) = 3 / (4 * 1) = 0.75
        a_p = 3.0
        mu_teo, sd_teo = 1.5, math.sqrt(0.75)
        u = rng.uniform(1e-12, 1.0, size=(m_replicas, n_muestra))
        mat = u ** (-1.0 / a_p)
    else:
        # Poisson(λ=2)
        mu_teo, sd_teo = 2.0, math.sqrt(2.0)
        mat = rng.poisson(lam=2.0, size=(m_replicas, n_muestra)).astype(float)

    medias = mat.mean(axis=1)
    se_teo = sd_teo / math.sqrt(n_muestra)
    z_est = (medias - mu_teo) / se_teo

    # Trayectoria LGN sobre una sucesión larga de hasta 2000 observaciones
    n_lgn = min(2000, m_replicas * n_muestra)
    serie_plana = mat.ravel()[:n_lgn]
    ns_lgn = np.arange(1, n_lgn + 1, dtype=float)
    prom_acum = np.cumsum(serie_plana) / ns_lgn

    # Estadístico de Kolmogorov-Smirnov empírico sup |F_M(z) - Φ(z)|
    z_ord = np.sort(z_est)
    cdf_teo = np.array([Phi_normal(float(zv)) for zv in z_ord])
    idx = np.arange(1, len(z_ord) + 1, dtype=float) / len(z_ord)
    idx_prev = np.arange(0, len(z_ord), dtype=float) / len(z_ord)
    ks_dist = float(max(np.max(np.abs(idx - cdf_teo)), np.max(np.abs(cdf_teo - idx_prev))))

    return {
        "mu_teo": mu_teo,
        "sd_teo": sd_teo,
        "se_teo": se_teo,
        "medias": medias,
        "z_est": z_est,
        "media_emp": float(np.mean(medias)),
        "se_emp": float(np.std(medias, ddof=1)),
        "ks_dist": ks_dist,
        "ns_lgn": ns_lgn,
        "prom_acum": prom_acum,
    }
