"""Carregamento das séries e parâmetros de referência do E1 (Vieira et al., 1997).

TODOS os valores abaixo são transcritos de dados/DADOS_ESTUDOS.md, seção E1
(nada é inventado). As séries em si são lidas dos CSVs de data/estudos/, gerados
por scripts/gerar_datasets.py a partir dos polinômios publicados.
"""
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent.parent
DIR_CSV = RAIZ / "data" / "estudos"

PORTAS = ["I", "II", "III", "IV", "V"]
# A/B = polinômio publicado; C = pontos experimentais digitalizados da Figura 2.
VARIANTES = ["A", "B", "C"]
# Portas da TAXA PRINCIPAL de aderência (variante C). A Porta V é mantida à parte
# porque os autores recomendam excluí-la da modelagem cinética (último segmento do
# reator, >90% da DQO removida) — embora sua digitalização valide (ver
# validar_variante_C). A Porta V é avaliada e reportada em seção própria.
PORTAS_C = ["I", "II", "III", "IV"]

REF_REGIME = {"I": 2090, "II": 582, "III": 206, "IV": 108, "V": 55}  # Tabela 1

# Biomassa média usada na conversão específico->volumétrico (DADOS_ESTUDOS.md)
X_MEDIA = 912         # mg VSS/L
X_FAIXA = (848, 1052)  # mg VSS/L  -> justifica tolerância de +-15%
TOL_PARAM = 0.15       # +-15% para k_max e k1 (variação da biomassa)

# Nº de parâmetros por modelo para o recálculo INDEPENDENTE de AIC/AICc/BIC.
# Segue o esperado do protocolo (2, 2, 3). A ferramenta usa 2 no Monod do CSTR
# (achado da auditoria) — não é alterada; isto é só para as métricas do teste.
P_MODELO = {"zero_order": 2, "first_order": 2, "monod": 3}

# Modelos aceitos como "acerto" de seleção (DADOS_ESTUDOS.md, §E1):
# "Monod ou primeira ordem vencendo; ordem zero perdendo. Se ordem zero, é falha."
MODELOS_ESPERADOS = {"monod", "first_order"}
MODELO_FALHA = "zero_order"

NOME_PT = {"zero_order": "Ordem Zero", "first_order": "Primeira Ordem", "monod": "Monod"}

# Parâmetros de referência convertidos para base volumétrica (X = 912 mg VSS/L),
# conforme a "tabela de conversão" de DADOS_ESTUDOS.md.
#   k_max em mgDQO/L/h ; k1 em 1/h ; Ks em mgDQO/L
# R_monod e R_first são o R (coef. de correlação) publicado nas Tabelas 4 e 5.
REFERENCIA = {
    "I":   {"k_max": 183.3, "k1": 0.0815, "Ks": 1221, "R_monod": 0.977, "R_first": 0.977},
    "II":  {"k_max": 55.6,  "k1": 0.0784, "Ks": 394,  "R_monod": 0.999, "R_first": 0.999},
    "III": {"k_max": 25.5,  "k1": 0.0732, "Ks": 131,  "R_monod": 0.976, "R_first": 0.977},
    "IV":  {"k_max": 10.0,  "k1": 0.0641, "Ks": 75,   "R_monod": 0.999, "R_first": 0.999},
    "V":   {"k_max": 1.8,   "k1": 0.0138, "Ks": 49,   "R_monod": 0.998, "R_first": 0.990},
}


def caminho_csv(porta, variante):
    if variante == "C":
        return DIR_CSV / f"e1_vieira_porta_{porta}_digitalizado.csv"
    return DIR_CSV / f"e1_vieira_porta_{porta}_{variante}.csv"


def _carregar_AB(caminho):
    t, c = [], []
    with open(caminho) as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha.startswith("#") or linha.startswith("Tempo"):
                continue
            a, b = linha.split(",")
            t.append(float(a)); c.append(float(b))
    return np.array(t), np.array(c)


def _carregar_C(caminho):
    """CSV do WebPlotDigitizer: 'X; Y' com vírgula decimal, sem cabeçalho, ordem
    invertida. Devolve (t, C) ordenados por t crescente."""
    pts = []
    for linha in Path(caminho).read_text().splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        x, y = linha.split(";")
        t = float(x.strip().replace(",", "."))
        c = float(y.strip().replace(",", "."))
        pts.append((t, c))
    pts.sort()
    return np.array([p[0] for p in pts]), np.array([p[1] for p in pts])


def carregar_serie(porta, variante):
    """Devolve (t, C) em arrays. Variante C = pontos digitalizados da Figura 2."""
    caminho = caminho_csv(porta, variante)
    return _carregar_C(caminho) if variante == "C" else _carregar_AB(caminho)


def validar_variante_C(porta):
    """Validação da série digitalizada (§ do DIGITALIZACAO_FIGURA2.md):
    âncora t=0 a <5% da Tabela 1; decrescente; 4 a 10 pontos.
    Retorna dict com o diagnóstico (não levanta exceção)."""
    t, c = carregar_serie(porta, "C")
    desvio = 100 * (c[0] - REF_REGIME[porta]) / REF_REGIME[porta]
    decrescente = bool(np.all(np.diff(c) < 0))
    n_ok = 4 <= len(c) <= 10
    return {
        "porta": porta, "n": len(c), "t0": float(t[0]), "c0": float(c[0]),
        "regime": REF_REGIME[porta], "desvio_pct": float(desvio),
        "ancora_ok": abs(desvio) <= 5, "decrescente": decrescente, "n_ok": n_ok,
        "valida": abs(desvio) <= 5 and decrescente and n_ok,
    }


def r2_publicado(porta, modelo):
    """R² publicado (= R²) para o modelo indicado. O artigo reporta R, não R²."""
    ref = REFERENCIA[porta]
    if modelo == "monod":
        return ref["R_monod"] ** 2
    if modelo == "first_order":
        return ref["R_first"] ** 2
    return None  # ordem zero não foi ajustada pelos autores


def params_esperados(porta, modelo):
    """Parâmetros publicados (convertidos) do modelo, no vocabulário da ferramenta."""
    ref = REFERENCIA[porta]
    if modelo == "monod":
        return {"kmax": ref["k_max"], "Ks": ref["Ks"]}
    if modelo == "first_order":
        return {"k1": ref["k1"]}
    return {}
