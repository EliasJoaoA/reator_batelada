"""Métricas estatísticas de aderência (seção 6 do protocolo).

Todas as funções operam sobre arrays 1-D de concentração experimental (C_exp) e
calculada pelo modelo (C_calc). Convenção: resíduo = C_exp - C_calc.

Cada métrica é conferida por teste unitário em test_metricas.py contra valores
calculados à mão. Nenhuma entra no relatório sem essa conferência.
"""
import numpy as np
from scipy import stats


# --------------------------------------------------------------------------- #
# 6.1 Qualidade do ajuste
# --------------------------------------------------------------------------- #
def rss(C_exp, C_calc):
    C_exp, C_calc = np.asarray(C_exp, float), np.asarray(C_calc, float)
    return float(np.sum((C_exp - C_calc) ** 2))


def tss(C_exp):
    C_exp = np.asarray(C_exp, float)
    return float(np.sum((C_exp - np.mean(C_exp)) ** 2))


def r2(C_exp, C_calc):
    t = tss(C_exp)
    return float("nan") if t == 0 else 1.0 - rss(C_exp, C_calc) / t


def rmse(C_exp, C_calc):
    n = len(C_exp)
    return float(np.sqrt(rss(C_exp, C_calc) / n))


def nrmse(C_exp, C_calc):
    return 100.0 * rmse(C_exp, C_calc) / float(np.mean(C_exp))


def mae(C_exp, C_calc):
    C_exp, C_calc = np.asarray(C_exp, float), np.asarray(C_calc, float)
    return float(np.mean(np.abs(C_exp - C_calc)))


def nmae(C_exp, C_calc):
    return 100.0 * mae(C_exp, C_calc) / float(np.mean(C_exp))


def mape(C_exp, C_calc):
    """MAPE (%). Protegido contra C_exp próximo de zero: emite aviso e ignora
    termos com |C_exp| < 1% da média (retornados em 'ignorados')."""
    C_exp, C_calc = np.asarray(C_exp, float), np.asarray(C_calc, float)
    limiar = 0.01 * np.mean(np.abs(C_exp))
    mask = np.abs(C_exp) >= limiar
    ignorados = int(np.sum(~mask))
    valor = 100.0 * float(np.mean(np.abs((C_exp[mask] - C_calc[mask]) / C_exp[mask])))
    aviso = None if ignorados == 0 else f"{ignorados} ponto(s) com |C_exp|<1% da média ignorados no MAPE"
    return valor, aviso


# --------------------------------------------------------------------------- #
# 6.2 Seleção entre modelos
# --------------------------------------------------------------------------- #
def aic(rss_val, n, p):
    return float(n * np.log(rss_val / n) + 2 * p)


def aicc(rss_val, n, p):
    """AICc; None quando n - p - 1 <= 0 (indefinido)."""
    denom = n - p - 1
    if denom <= 0:
        return None
    return aic(rss_val, n, p) + (2 * p * (p + 1)) / denom


def bic(rss_val, n, p):
    return float(n * np.log(rss_val / n) + p * np.log(n))


def classificar_delta_aic(d):
    if d <= 2:
        return "modelos equivalentes"
    if d <= 4:
        return "evidência fraca contra o maior AIC"
    if d <= 7:
        return "evidência moderada contra o maior AIC"
    if d <= 10:
        return "evidência forte contra o maior AIC"
    return "forte evidência contra o maior AIC"


# --------------------------------------------------------------------------- #
# 6.3 Análise de resíduos
# --------------------------------------------------------------------------- #
def residuos(C_exp, C_calc):
    return np.asarray(C_exp, float) - np.asarray(C_calc, float)


def durbin_watson(res):
    """DW = sum((e_i - e_{i-1})^2) / sum(e_i^2). ~2 sem autocorrelação."""
    res = np.asarray(res, float)
    denom = float(np.sum(res ** 2))
    if denom == 0:
        return float("nan")
    return float(np.sum(np.diff(res) ** 2) / denom)


def shapiro_wilk(res):
    """Retorna (W, p) ou (None, None) se n < 3 (indefinido)."""
    res = np.asarray(res, float)
    if len(res) < 3:
        return None, None
    W, p = stats.shapiro(res)
    return float(W), float(p)


# --------------------------------------------------------------------------- #
# Classificações verbais (para o relatório)
# --------------------------------------------------------------------------- #
def qualidade_nrmse(v):
    if v < 10: return "Excelente"
    if v < 20: return "Muito boa"
    if v < 30: return "Boa"
    if v < 50: return "Aceitável"
    return "Insatisfatória"


def qualidade_mape(v):
    if v < 10: return "Excelente"
    if v < 20: return "Boa"
    if v < 50: return "Razoável"
    return "Fraca"


def qualidade_r2(v):
    if v > 0.99: return "Excelente"
    if v >= 0.95: return "Muito bom"
    if v >= 0.90: return "Bom"
    if v >= 0.80: return "Aceitável"
    return "Insatisfatório"


def erp(estimado, publicado):
    """Erro relativo percentual."""
    return 100.0 * (estimado - publicado) / publicado


def classificar_erp(erp_val):
    a = abs(erp_val)
    if a < 10: return "excelente"
    if a < 20: return "aceitável"
    return "insatisfatório"
