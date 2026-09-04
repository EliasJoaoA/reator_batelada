"""Testes unitários das métricas (seção 6) contra valores calculados à mão.

Caso de referência:
    C_exp  = [10, 8, 6, 4]      C_calc = [9, 8, 7, 5]
    resíduo e = C_exp - C_calc = [1, 0, -1, -1]
    RSS = 3 ; n = 4 ; média(C_exp) = 7 ; TSS = 20
"""
import math
import pytest
from tests.aderencia import metricas as m

C_EXP = [10, 8, 6, 4]
C_CALC = [9, 8, 7, 5]
TOL = 1e-9


def test_rss_tss():
    assert m.rss(C_EXP, C_CALC) == pytest.approx(3.0, abs=TOL)
    assert m.tss(C_EXP) == pytest.approx(20.0, abs=TOL)


def test_r2():
    assert m.r2(C_EXP, C_CALC) == pytest.approx(0.85, abs=TOL)


def test_rmse_nrmse():
    assert m.rmse(C_EXP, C_CALC) == pytest.approx(math.sqrt(0.75), abs=TOL)
    assert m.nrmse(C_EXP, C_CALC) == pytest.approx(100 * math.sqrt(0.75) / 7, abs=TOL)


def test_mae_nmae():
    assert m.mae(C_EXP, C_CALC) == pytest.approx(0.75, abs=TOL)
    assert m.nmae(C_EXP, C_CALC) == pytest.approx(100 * 0.75 / 7, abs=TOL)


def test_mape():
    valor, aviso = m.mape(C_EXP, C_CALC)
    assert valor == pytest.approx(12.9166666667, abs=1e-7)
    assert aviso is None  # mínimo 4 >> 1% da média (0.07)


def test_mape_protege_zero():
    # ponto com C_exp ~0 deve ser ignorado e gerar aviso
    valor, aviso = m.mape([100, 100, 0.001], [90, 110, 50])
    assert aviso is not None
    assert math.isfinite(valor)


def test_aic():
    r = m.rss(C_EXP, C_CALC)
    assert m.aic(r, 4, 2) == pytest.approx(4 * math.log(0.75) + 4, abs=TOL)


def test_aicc_definido():
    r = m.rss(C_EXP, C_CALC)
    esperado = 4 * math.log(0.75) + 4 + (2 * 2 * 3) / (4 - 2 - 1)
    assert m.aicc(r, 4, 2) == pytest.approx(esperado, abs=TOL)


def test_aicc_indefinido():
    # n - p - 1 <= 0  ->  None
    assert m.aicc(5.0, 3, 2) is None
    assert m.aicc(5.0, 4, 3) is None


def test_bic():
    r = m.rss(C_EXP, C_CALC)
    assert m.bic(r, 4, 2) == pytest.approx(4 * math.log(0.75) + 2 * math.log(4), abs=TOL)


def test_durbin_watson():
    res = m.residuos(C_EXP, C_CALC)
    assert m.durbin_watson(res) == pytest.approx(2.0 / 3.0, abs=TOL)


def test_shapiro_pequeno_indefinido():
    W, p = m.shapiro_wilk([1.0, 2.0])
    assert W is None and p is None


def test_delta_aic_classes():
    assert "equivalentes" in m.classificar_delta_aic(1.0)
    assert "fraca" in m.classificar_delta_aic(3.0)
    assert "moderada" in m.classificar_delta_aic(5.0)
    assert "forte" in m.classificar_delta_aic(12.0)


def test_erp_e_classe():
    assert m.erp(110, 100) == pytest.approx(10.0, abs=TOL)
    assert m.classificar_erp(5) == "excelente"
    assert m.classificar_erp(15) == "aceitável"
    assert m.classificar_erp(25) == "insatisfatório"


def test_qualidades():
    assert m.qualidade_r2(0.995) == "Excelente"
    assert m.qualidade_r2(0.97) == "Muito bom"
    assert m.qualidade_nrmse(5) == "Excelente"
    assert m.qualidade_mape(15) == "Boa"
