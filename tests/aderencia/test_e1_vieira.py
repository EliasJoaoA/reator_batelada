"""Testes de aderência E1 — Vieira, Zaiat & Foresti (1997).

Três asserções independentes por série (§4 do protocolo):
  (a) seleção de modelo   — não pode ser ordem zero; deve ser Monod ou 1ª ordem
  (b) aderência de parâmetros — |ERP| < 20% para cada parâmetro do modelo escolhido
  (c) qualidade do ajuste — R² da ferramenta > 0,95

Cada série é registrada no JSON ANTES das asserções (via fixture `registrar`),
então nenhuma falha impede o registro. Falhas são achados legítimos: a ferramenta
NÃO é ajustada para passar (Regra 2).
"""
import pytest

from tests.aderencia.avaliacao import avaliar_serie
from tests.aderencia import datasets as ds

# A/B para todas as portas; C (digitalizado) só para I-IV (Porta V reprovou a
# validação da digitalização — ver test_validacao_digitalizacao_C).
CASOS = [(p, v) for p in ds.PORTAS for v in ("A", "B")] + [(p, "C") for p in ds.PORTAS_C]
IDS = [f"{p}-{v}" for p, v in CASOS]


@pytest.mark.parametrize("porta", ds.PORTAS_C)
def test_validacao_digitalizacao_C(porta):
    """Portas I-IV: âncora t=0 a <5% da Tabela 1, decrescente, 4-10 pontos."""
    v = ds.validar_variante_C(porta)
    assert v["valida"], f"Porta {porta} (variante C) reprovou validação: {v}"


def test_porta_V_digitalizacao_reprovada():
    """Documenta a reprovação conhecida da Porta V (erro de calibração)."""
    v = ds.validar_variante_C("V")
    assert not v["valida"], "Porta V deveria estar reprovada (âncora +17,8%, crescente)."


@pytest.fixture
def registrar(coletor):
    def _reg(res):
        coletor[f"{res['porta']}_{res['variante']}"] = res
    return _reg


@pytest.mark.parametrize("porta,variante", CASOS, ids=IDS)
def test_selecao_modelo(porta, variante, registrar):
    r = avaliar_serie(porta, variante)
    registrar(r)
    assert r["selecionado"] != ds.MODELO_FALHA, (
        f"Porta {porta}/{variante}: ferramenta selecionou ORDEM ZERO — "
        f"falha explícita segundo DADOS_ESTUDOS.md (§E1)."
    )
    assert r["selecionado"] in ds.MODELOS_ESPERADOS, (
        f"Porta {porta}/{variante}: modelo '{r['selecionado']}' fora do esperado "
        f"{ds.MODELOS_ESPERADOS}."
    )


@pytest.mark.parametrize("porta,variante", CASOS, ids=IDS)
def test_aderencia_parametros(porta, variante, registrar):
    r = avaliar_serie(porta, variante)
    registrar(r)
    assert r["params"], f"Porta {porta}/{variante}: sem parâmetros para comparar."
    ruins = {k: round(v["erp"], 1) for k, v in r["params"].items() if abs(v["erp"]) >= 20}
    assert not ruins, (
        f"Porta {porta}/{variante}: erro relativo >= 20% em {ruins} "
        f"(publicado x estimado registrados no JSON)."
    )


@pytest.mark.parametrize("porta,variante", CASOS, ids=IDS)
def test_qualidade_ajuste(porta, variante, registrar):
    r = avaliar_serie(porta, variante)
    registrar(r)
    assert r["r2_ferramenta"] is not None, f"Porta {porta}/{variante}: R² indefinido."
    assert r["r2_ferramenta"] > 0.95, (
        f"Porta {porta}/{variante}: R² da ferramenta {r['r2_ferramenta']:.4f} <= 0,95."
    )
