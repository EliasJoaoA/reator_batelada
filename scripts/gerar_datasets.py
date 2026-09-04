"""Gera os CSVs de entrada dos testes de aderência (E1 — Vieira et al., 1997).

Fonte: dados/DADOS_ESTUDOS.md, seção E1. As séries são obtidas avaliando os
polinômios de 2º grau da Tabela 2 do artigo (S_b(t), mgDQO/L; t em h) — portanto
NÃO são pontos experimentais brutos, e sim um ajuste já publicado pelos autores.
Essa origem é registrada no cabeçalho de cada CSV e deve constar no relatório.

Duas variantes por porta:
  A — t = 0, 3, 6, 9, 12 h            (5 pontos, amostragem do artigo)
  B — t = 0, 1, 2, ..., 12 h          (13 pontos, para sensibilidade do AIC)

Execução única; os CSVs são versionados no git e lidos pelos testes (não
regenerados). Determinístico (avaliação polinomial, sem aleatoriedade).
"""
from pathlib import Path

# (a, b, c) de  a*t^2 + b*t + c   e  R publicado (Tabela 2)
POLINOMIOS = {
    "I":   (2.206, -135.016, 2166.612, 0.979),
    "II":  (0.460,  -32.549,  576.000, 0.999),
    "III": (0.255,  -14.362,  202.208, 0.993),
    "IV":  (0.077,   -5.743,  107.537, 0.999),
    "V":   (0.003,   -0.801,   55.056, 0.998),
}
# Concentração de regime permanente (Tabela 1) — para validar S_b(0)
REGIME = {"I": 2090, "II": 582, "III": 206, "IV": 108, "V": 55}

VARIANTES = {
    "A": [0, 3, 6, 9, 12],
    "B": list(range(0, 13)),
}

OUT = Path(__file__).resolve().parent.parent / "data" / "estudos"


def sb(t, a, b, c):
    return a * t * t + b * t + c


def gerar():
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"{'Porta':5} {'Var':3} {'n':>2} {'Sb(0)':>9} {'RegPerm':>7} {'desvio%':>8} {'ok?':>5}")
    problemas = []
    for porta, (a, b, c, R) in POLINOMIOS.items():
        # validação: S_b(0) dentro de ±10% do regime permanente (Tabela 1)
        sb0 = sb(0, a, b, c)
        desvio = 100 * (sb0 - REGIME[porta]) / REGIME[porta]
        ok = abs(desvio) <= 10
        if not ok:
            problemas.append((porta, desvio))
        for var, tempos in VARIANTES.items():
            linhas = [(t, round(sb(t, a, b, c), 4)) for t in tempos]
            fname = OUT / f"e1_vieira_porta_{porta}_{var}.csv"
            with open(fname, "w") as f:
                f.write(f"# Estudo: E1 — Vieira, Zaiat & Foresti (1997), Environ. Technol. 18(9):953-957\n")
                f.write(f"# Porta: {porta}  | Variante: {var} ({'amostragem do artigo' if var=='A' else 'densa'})\n")
                f.write(f"# Origem: POLINOMIO PUBLICADO (Tabela 2), NAO ponto experimental bruto\n")
                f.write(f"# Polinomio S_b(t) = {a}*t^2 + {b}*t + {c}  [mgDQO/L, t em h]  | R_publicado={R}\n")
                f.write(f"# Regime permanente (Tabela 1) = {REGIME[porta]} mgDQO/L ; S_b(0)={sb0:.2f} (desvio {desvio:+.2f}%)\n")
                f.write("Tempo,Concentração\n")
                for t, v in linhas:
                    f.write(f"{t},{v}\n")
            print(f"{porta:5} {var:3} {len(tempos):>2} {sb0:9.2f} {REGIME[porta]:>7} {desvio:+8.2f} {str(ok):>5}")
    if problemas:
        raise SystemExit(f"ERRO de transcrição: S_b(0) fora de ±10% em {problemas}")
    print(f"\nOK — 10 CSVs gerados em {OUT}")


if __name__ == "__main__":
    gerar()
