"""Motor de avaliação de aderência de uma série (E1).

Roda a ferramenta (kinetics.KineticModels) sobre a série, recalcula de forma
independente as métricas da seção 6 e monta o veredito da seção 6.5. É usado
tanto pelos testes (test_e1_vieira.py) quanto pelo gerador de relatório.
"""
from functools import lru_cache
import numpy as np

from kinetics import KineticModels
from tests.aderencia import metricas as m
from tests.aderencia import datasets as ds

MODELOS = ["zero_order", "first_order", "monod"]


def _metricas_modelo(C_exp, C_calc, p):
    n = len(C_exp)
    r = m.rss(C_exp, C_calc)
    mape_val, mape_aviso = m.mape(C_exp, C_calc)
    return {
        "n": n, "p": p, "rss": r,
        "r2": m.r2(C_exp, C_calc),
        "rmse": m.rmse(C_exp, C_calc),
        "nrmse": m.nrmse(C_exp, C_calc),
        "mae": m.mae(C_exp, C_calc),
        "nmae": m.nmae(C_exp, C_calc),
        "mape": mape_val, "mape_aviso": mape_aviso,
        "aic": m.aic(r, n, p),
        "aicc": m.aicc(r, n, p),
        "bic": m.bic(r, n, p),
    }


def _vencedor(metricas_por_modelo, criterio):
    """Modelo de menor valor do critério ('aic'|'aicc'|'bic'); ignora None."""
    validos = {k: v[criterio] for k, v in metricas_por_modelo.items() if v[criterio] is not None}
    if not validos:
        return None
    return min(validos, key=validos.get)


@lru_cache(maxsize=None)
def avaliar_serie(porta, variante):
    t, C = ds.carregar_serie(porta, variante)
    n = len(C)
    km = KineticModels(t, C)
    resultados = km.fit_all()

    # --- métricas independentes por modelo ---
    met = {}
    C_pred = {}
    for mod in MODELOS:
        res = resultados.get(mod, {})
        if "C_pred" not in res:
            met[mod] = None
            continue
        C_pred[mod] = np.asarray(res["C_pred"], float)
        met[mod] = _metricas_modelo(C, C_pred[mod], ds.P_MODELO[mod])

    met_ok = {k: v for k, v in met.items() if v is not None}

    # --- seleção da ferramenta (menor AIC / flag is_best) ---
    selecionado = next((k for k in MODELOS if resultados.get(k, {}).get("is_best")), None)

    # --- vencedores independentes por AIC/AICc/BIC ---
    venc = {c: _vencedor(met_ok, c) for c in ("aic", "aicc", "bic")}
    concordancia_ic = len(set(v for v in venc.values() if v is not None)) == 1

    # --- ΔAIC entre 1º e 2º colocados (por AIC) ---
    aics = sorted((v["aic"], k) for k, v in met_ok.items())
    delta_aic_2o = (aics[1][0] - aics[0][0]) if len(aics) >= 2 else float("inf")
    conclusiva = delta_aic_2o > 2
    delta_por_modelo = {k: v["aic"] - aics[0][0] for k, v in met_ok.items()}

    acerto_modelo = selecionado in ds.MODELOS_ESPERADOS

    # --- aderência de parâmetros do modelo selecionado ---
    params = {}
    if selecionado in ("monod", "first_order"):
        esperados = ds.params_esperados(porta, selecionado)
        estimados = resultados[selecionado].get("params", {})
        for nome, pub in esperados.items():
            est = float(estimados.get(nome, float("nan")))
            e = m.erp(est, pub)
            params[nome] = {
                "publicado": pub, "estimado": est,
                "erp": e, "classe": m.classificar_erp(e),
                "dentro_15pct": abs(e) <= 100 * ds.TOL_PARAM,
            }

    # --- R² ferramenta vs publicado ---
    r2_ferr = met[selecionado]["r2"] if selecionado in met_ok else None
    r2_pub = ds.r2_publicado(porta, selecionado) if selecionado else None

    # --- resíduos do modelo selecionado ---
    residuo = None
    if selecionado in met_ok:
        e = m.residuos(C, C_pred[selecionado])
        W, p = m.shapiro_wilk(e)
        poder_insuf = n < 8
        residuo = {
            "media": float(np.mean(e)), "desvio": float(np.std(e, ddof=1)) if n > 1 else 0.0,
            "shapiro_W": W, "shapiro_p": p,
            "durbin_watson": m.durbin_watson(e),
            "poder_insuficiente": poder_insuf,
            "residuos": [float(x) for x in e],
        }

    # --- veredito §6.5 ---
    criterios = {}
    criterios["modelo_esperado"] = acerto_modelo
    criterios["r2>0.95"] = (r2_ferr is not None and r2_ferr > 0.95)
    criterios["nrmse<10"] = (selecionado in met_ok and met[selecionado]["nrmse"] < 10)
    criterios["erp<20"] = all(abs(v["erp"]) < 20 for v in params.values()) if params else False
    if residuo is not None:
        # Com n < 8 (poder insuficiente) Shapiro e Durbin-Watson não são
        # conclusivos (DW nem tem valor crítico tabelado) -> não gatilham falha.
        poder = residuo["poder_insuficiente"]
        criterios["shapiro_p>0.05"] = poder or (residuo["shapiro_p"] is not None and residuo["shapiro_p"] > 0.05)
        criterios["dw_1.5_2.5"] = poder or (1.5 <= residuo["durbin_watson"] <= 2.5)
    else:
        criterios["shapiro_p>0.05"] = False
        criterios["dw_1.5_2.5"] = False
    falhou = [k for k, v in criterios.items() if not v]
    aderente = len(falhou) == 0

    return {
        "porta": porta, "variante": variante, "n": n,
        "t": [float(x) for x in t], "C": [float(x) for x in C],
        "selecionado": selecionado,
        "acerto_modelo": acerto_modelo,
        "vencedores_ic": venc, "concordancia_ic": concordancia_ic,
        "delta_aic_2o": delta_aic_2o, "selecao_conclusiva": conclusiva,
        "delta_aic_por_modelo": delta_por_modelo,
        "metricas": met, "params": params,
        "r2_ferramenta": r2_ferr, "r2_publicado": r2_pub,
        "residuo": residuo,
        "criterios": criterios, "criterios_falhos": falhou, "aderente": aderente,
    }
