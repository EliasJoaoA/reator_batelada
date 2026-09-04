# Relatório de aderência — E1 (Vieira, Zaiat & Foresti, 1997)

*Gerado em 2026-09-04 16:37 · versão do código testada: `4734a4c` · ferramenta: identificação automática de modelos cinéticos (ordem zero, primeira ordem, Monod).*

> **Origem dos dados.** As 5 séries provêm dos polinômios de 2º grau publicados na Tabela 2 do artigo (S_b(t), mgDQO/L), avaliados em duas variantes: **A** (t = 0, 3, 6, 9, 12 h; 5 pontos, amostragem original) e **B** (t = 0…12 h; 13 pontos). Por serem um ajuste já publicado, os pontos são mais suaves que a medição bruta — o teste é, portanto, **favorável à ferramenta**; a digitalização da Figura 2 do artigo fica como refinamento recomendado.

## 1. Seleção de modelo

Esperado (DADOS_ESTUDOS.md): **Monod ou primeira ordem**; ordem zero seria falha.

| Porta | Var | Esperado | Obtido | ΔAIC p/ 2º | Conclusiva (ΔAIC>2) | AIC/AICc/BIC concordam |
|---|---|---|---|---|---|---|
| I | A | Monod/1ª ordem | Monod | 30.95 | sim | sim |
| I | B | Monod/1ª ordem | Monod | 79.94 | sim | sim |
| II | A | Monod/1ª ordem | Monod | 30.87 | sim | sim |
| II | B | Monod/1ª ordem | Monod | 79.71 | sim | sim |
| III | A | Monod/1ª ordem | Monod | 27.77 | sim | sim |
| III | B | Monod/1ª ordem | Monod | 72.02 | sim | sim |
| IV | A | Monod/1ª ordem | Monod | 31.66 | sim | sim |
| IV | B | Monod/1ª ordem | Monod | 81.70 | sim | sim |
| V | A | Monod/1ª ordem | Monod | 46.51 | sim | sim |
| V | B | Monod/1ª ordem | Monod | 119.79 | sim | sim |

## 2. Qualidade do ajuste (modelo selecionado)

| Porta | Var | R² (classe) | RMSE | nRMSE % (classe) | MAE | nMAE % | MAPE % (classe) |
|---|---|---|---|---|---|---|---|
| I | A | 1.0000 (Excelente) | 1.00 | 0.07 (Excelente) | 0.81 | 0.05 | 0.07 (Excelente) |
| I | B | 1.0000 (Excelente) | 0.96 | 0.07 (Excelente) | 0.83 | 0.06 | 0.06 (Excelente) |
| II | A | 1.0000 (Excelente) | 0.25 | 0.06 (Excelente) | 0.20 | 0.05 | 0.06 (Excelente) |
| II | B | 1.0000 (Excelente) | 0.24 | 0.06 (Excelente) | 0.21 | 0.05 | 0.06 (Excelente) |
| III | A | 1.0000 (Excelente) | 0.18 | 0.14 (Excelente) | 0.15 | 0.11 | 0.14 (Excelente) |
| III | B | 1.0000 (Excelente) | 0.17 | 0.13 (Excelente) | 0.15 | 0.12 | 0.14 (Excelente) |
| IV | A | 1.0000 (Excelente) | 0.04 | 0.05 (Excelente) | 0.03 | 0.04 | 0.04 (Excelente) |
| IV | B | 1.0000 (Excelente) | 0.04 | 0.05 (Excelente) | 0.03 | 0.04 | 0.04 (Excelente) |
| V | A | 1.0000 (Excelente) | 0.00 | 0.00 (Excelente) | 0.00 | 0.00 | 0.00 (Excelente) |
| V | B | 1.0000 (Excelente) | 0.00 | 0.00 (Excelente) | 0.00 | 0.00 | 0.00 (Excelente) |

*Nota: R² próximo de 1,000 reflete o uso do polinômio suavizado; o R² publicado pelos autores (do ajuste aos pontos reais) é menor — ver seção 3.*

## 3. Concordância com os parâmetros publicados

Referência convertida para base volumétrica (X = 912 mg VSS/L). Tolerância de projeto: ±15 % (k_max, k₁) pela variação da biomassa (848–1052 mg VSS/L); classe por |ERP|: <10 % excelente, <20 % aceitável, ≥20 % insatisfatório.

| Porta | Var | R² ferramenta | R² publicado | Parâmetro | Publicado | Estimado | ERP % | Classe |
|---|---|---|---|---|---|---|---|---|
| I | A | 1.0000 | 0.9545 | kmax | 183.3 | 237.1 | +29.4 | insatisfatório |
| | | | | Ks | 1221 | 1681 | +37.7 | insatisfatório |
| I | B | 1.0000 | 0.9545 | kmax | 183.3 | 239.4 | +30.6 | insatisfatório |
| | | | | Ks | 1221 | 1714 | +40.4 | insatisfatório |
| II | A | 1.0000 | 0.9980 | kmax | 55.6 | 54.41 | -2.1 | excelente |
| | | | | Ks | 394 | 397.4 | +0.9 | excelente |
| II | B | 1.0000 | 0.9980 | kmax | 55.6 | 54.96 | -1.2 | excelente |
| | | | | Ks | 394 | 406.1 | +3.1 | excelente |
| III | A | 1.0000 | 0.9526 | kmax | 25.5 | 22.78 | -10.7 | aceitável |
| | | | | Ks | 131 | 124.4 | -5.0 | excelente |
| III | B | 1.0000 | 0.9526 | kmax | 25.5 | 23.08 | -9.5 | excelente |
| | | | | Ks | 131 | 128.1 | -2.2 | excelente |
| IV | A | 1.0000 | 0.9980 | kmax | 10 | 9.753 | -2.5 | excelente |
| | | | | Ks | 75 | 76.83 | +2.4 | excelente |
| IV | B | 1.0000 | 0.9980 | kmax | 10 | 9.841 | -1.6 | excelente |
| | | | | Ks | 75 | 78.32 | +4.4 | excelente |
| V | A | 1.0000 | 0.9960 | kmax | 1.8 | 1.584 | -12.0 | aceitável |
| | | | | Ks | 49 | 53.88 | +10.0 | excelente |
| V | B | 1.0000 | 0.9960 | kmax | 1.8 | 1.587 | -11.8 | aceitável |
| | | | | Ks | 49 | 54.08 | +10.4 | aceitável |

## 4. Análise de resíduos (modelo selecionado)

![resíduo × tempo](figuras/e1_residuo_t_20260904.png)

![resíduo × predito](figuras/e1_residuo_predito_20260904.png)

| Porta | Var | Média | Desvio | Shapiro-Wilk p | Durbin-Watson | Observação |
|---|---|---|---|---|---|---|
| I | A | -0.136 | 1.110 | 0.945 | 2.344 | poder insuficiente (n<8) |
| I | B | -0.187 | 0.985 | 0.489 | 0.458 | autocorrelação positiva |
| II | A | -0.035 | 0.275 | 0.922 | 2.342 | poder insuficiente (n<8) |
| II | B | -0.046 | 0.243 | 0.469 | 0.469 | autocorrelação positiva |
| III | A | -0.025 | 0.201 | 0.922 | 2.348 | poder insuficiente (n<8) |
| III | B | -0.034 | 0.177 | 0.533 | 0.464 | autocorrelação positiva |
| IV | A | -0.005 | 0.042 | 0.921 | 2.341 | poder insuficiente (n<8) |
| IV | B | -0.007 | 0.037 | 0.450 | 0.469 | autocorrelação positiva |
| V | A | -0.000 | 0.000 | 0.892 | 2.330 | poder insuficiente (n<8) |
| V | B | -0.000 | 0.000 | 0.374 | 0.470 | autocorrelação positiva |

**Teste agrupado (pool) — variante B, resíduos padronizados das 5 portas:** n = 65, Shapiro-Wilk W = 0.925, p = 0.001. Rejeita normalidade (p≤0,05) — indício de desvio estrutural.

## 5. Veredito de aderência (§6.5)

Critérios (todos simultâneos): modelo esperado · R²>0,95 · nRMSE<10 % · |ERP|<20 % · Shapiro p>0,05 (ou poder insuf.) · Durbin-Watson ∈ [1,5; 2,5].

| Porta | Var | Aderente? | Critério(s) que falharam |
|---|---|---|---|
| I | A | ⚠️ parcial | erp<20 |
| I | B | ⚠️ parcial | erp<20, dw_1.5_2.5 |
| II | A | ✅ sim | — |
| II | B | ⚠️ parcial | dw_1.5_2.5 |
| III | A | ✅ sim | — |
| III | B | ⚠️ parcial | dw_1.5_2.5 |
| IV | A | ✅ sim | — |
| IV | B | ⚠️ parcial | dw_1.5_2.5 |
| V | A | ✅ sim | — |
| V | B | ⚠️ parcial | dw_1.5_2.5 |

**Taxa de aderência global:** 4/10 séries (40 %). **Por configuração:** batelada 4/10; CSTR — não coberto pelo E1 (nenhum dos estudos traz pares TDH × concentração; ver limitações).

## 6. Figura de ajuste

![ajuste Monod](figuras/e1_ajuste_20260904.png)

## 7. Casos discordantes — diagnóstico

- **Seleção de modelo:** nenhuma discordância — a ferramenta escolheu **Monod em todas as 10 séries**, dentro do esperado (Monod ou 1ª ordem), com ΔAIC ≫ 2 sobre o 2º colocado (seleção sempre conclusiva). Ordem zero nunca venceu.

- **Parâmetros — Porta I:** kmax e Ks superestimados (~+30 % e ~+40 %). É a série de maior concentração (S_b(0) ≈ 2167 mgDQO/L, muito acima de K_s), faixa em que o Monod fica pouco identificável e kmax/Ks se compensam. Nas Portas II–V o erro cai para ≤12 %. Trata-se de limitação de identificabilidade, não de defeito de implementação; correção (ex.: fixar C₀, reparametrizar) é decisão separada.

- **Durbin-Watson na variante B:** resíduos com autocorrelação positiva na maioria das portas (DW < 1,5). Esperado: um polinômio de 2º grau não é exatamente uma curva de Monod, então sobra estrutura no resíduo, detectável com 13 pontos (na variante A, com 5 pontos, o teste não tem poder). O pool padronizado confirma o diagnóstico.

## 8. Limitações observadas

1. **Dados suavizados:** séries reconstruídas de polinômios publicados, não de pontos brutos — favorece a ferramenta (R² ≈ 1). Digitalizar a Figura 2 do artigo elevaria o rigor.

2. **CSTR sem validação experimental:** o E1 é batelada; nenhum dos três estudos triados traz pares TDH × concentração efluente em regime permanente.

3. **Discrepância de AIC no Monod (achado de auditoria):** a ferramenta usa p = 3 no Monod da batelada e p = 2 no do CSTR; além disso, na batelada o C₀ é fixado (2 parâmetros livres reais). As métricas deste relatório recalculam AIC/AICc/BIC com p = (2, 2, 3), de forma independente.

4. **Poder estatístico:** testes de resíduo na variante A (n=5) marcados como poder insuficiente.


---
*Métricas conferidas por testes unitários (`tests/aderencia/test_metricas.py`). Bland-Altman/ICC (§6.4) e teste negativo (§5) fora do escopo desta entrega. Escopo: apenas E1.*
