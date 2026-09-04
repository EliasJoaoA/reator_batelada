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
VARIANTES = ["A", "B"]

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
    return DIR_CSV / f"e1_vieira_porta_{porta}_{variante}.csv"


def carregar_serie(porta, variante):
    """Lê o CSV (ignorando linhas de comentário '#') e devolve (t, C) em arrays."""
    caminho = caminho_csv(porta, variante)
    t, c = [], []
    with open(caminho) as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha.startswith("#") or linha.startswith("Tempo"):
                continue
            a, b = linha.split(",")
            t.append(float(a)); c.append(float(b))
    return np.array(t), np.array(c)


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
