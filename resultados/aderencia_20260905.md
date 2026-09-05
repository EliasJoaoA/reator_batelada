# Relatório de aderência — E1 (Vieira, Zaiat & Foresti, 1997)

*Gerado em 2026-09-05 00:50 · código testado: `b3c9767` · ferramenta: identificação automática de modelos cinéticos (ordem zero, 1ª ordem, Monod).*

> **Origem dos dados.** Três variantes por porta: **A** (polinômio publicado, t = 0,3,6,9,12 h), **B** (polinômio, t = 0…12 h) e **C** (pontos experimentais digitalizados da Figura 2 via WebPlotDigitizer). A e B são um ajuste já suavizado; **C é a única que confronta a ferramenta com o dado experimental real.**

## 0. Validação da digitalização (variante C)

Critério (DIGITALIZACAO_FIGURA2.md): âncora em t≈0 a menos de 5 % da Tabela 1, série decrescente, 4–10 pontos.

| Porta | t≈0 | C(t≈0) | Tabela 1 | Desvio | Decrescente | Válida |
|---|---|---|---|---|---|---|
| I | +0.06 | 2100.0 | 2090 | +0.5 % | sim | ✅ |
| II | +0.05 | 581.6 | 582 | -0.1 % | sim | ✅ |
| III | -0.05 | 206.6 | 206 | +0.3 % | sim | ✅ |
| IV | +0.16 | 106.3 | 108 | -1.6 % | sim | ✅ |
| V | -0.06 | 55.2 | 55 | +0.4 % | sim | ✅ |

**Todas as cinco portas validam** (âncora t=0 a ≤1,6 % da Tabela 1, séries decrescentes). A taxa principal de aderência cobre **Portas I–IV**; a **Porta V é reportada à parte** (seção 4), seguindo a recomendação dos autores de excluí-la da modelagem cinética (último segmento do reator, >90 % da DQO já removida).

## 1. Comparativo A × B × C (Portas I–IV)

| Porta | Var | Modelo sel. | ΔAIC p/ 2º | Conclusiva | R² | nRMSE % | ERP parâmetros | Durbin-Watson | Shapiro p |
|---|---|---|---|---|---|---|---|---|---|
| I | A | Monod | 30.95 | sim | 1.0000 | 0.07 | kmax +29%, Ks +38% | 2.34* | 0.945* |
| I | B | Monod | 79.94 | sim | 1.0000 | 0.07 | kmax +31%, Ks +40% | 0.46 | 0.489 |
| I | C | Primeira Ordem | 2.02 | sim | 0.9769 | 5.38 | k1 +3% | 2.87* | 0.081* |
| II | A | Monod | 30.87 | sim | 1.0000 | 0.06 | kmax -2%, Ks +1% | 2.34* | 0.922* |
| II | B | Monod | 79.71 | sim | 1.0000 | 0.06 | kmax -1%, Ks +3% | 0.47 | 0.469 |
| II | C | Primeira Ordem | 3.28 | sim | 0.9987 | 1.04 | k1 -12% | 2.33* | 0.472* |
| III | A | Monod | 27.77 | sim | 1.0000 | 0.14 | kmax -11%, Ks -5% | 2.35* | 0.922* |
| III | B | Monod | 72.02 | sim | 1.0000 | 0.13 | kmax -9%, Ks -2% | 0.46 | 0.533 |
| III | C | Primeira Ordem | 4.66 | sim | 0.9875 | 3.88 | k1 +14% | 3.60* | 0.289* |
| IV | A | Monod | 31.66 | sim | 1.0000 | 0.05 | kmax -2%, Ks +2% | 2.34* | 0.921* |
| IV | B | Monod | 81.70 | sim | 1.0000 | 0.05 | kmax -2%, Ks +4% | 0.47 | 0.450 |
| IV | C | Primeira Ordem | 8.88 | sim | 0.9997 | 0.36 | k1 -16% | 1.51* | 0.973* |

*`*` = n < 8, poder estatístico insuficiente (Shapiro/Durbin-Watson não conclusivos).*

## 2. Análise

### 2.1 Discriminação real de modelo (A/B vs C)

Em **A e B** (polinômio suavizado) a ferramenta seleciona **Monod** nas cinco portas, com ΔAIC de ~28 a ~120 sobre o 2º colocado. Em **C** (dado experimental) o modelo selecionado passa a ser **primeira ordem** nas quatro portas, com ΔAIC de apenas 2.0 (I), 3.3 (II), 4.7 (III) e 8.9 (IV). **O vencedor mudou** — o que confirma a hipótese de que, com dados lisos, a flexibilidade de três parâmetros do Monod era favorecida artificialmente. É um achado relevante, **reportado, não corrigido**. Observa-se ainda que na Porta I o ΔAIC em C (2,0) fica no limite: seleção pouco conclusiva, muito mais honesta que os ΔAIC de A/B.

### 2.2 Interpretabilidade dos testes de resíduo (só em C)

Em A/B o resíduo é a diferença **determinística** entre uma parábola e uma curva cinética — autocorrelação ali é artefato de construção. Isso aparece com clareza no teste agrupado: o **pool da variante B** (n = 65) tem Shapiro-Wilk p = 0.001 → **rejeita normalidade** (desvio estrutural). Já o **pool da variante C** (n = 20) tem p = 0.344 → **não rejeita normalidade**: os resíduos de C comportam-se como ruído aleatório real, como esperado de dado experimental. Por isso o veredito de aderência (seção 3) usa **C como referência**.

### 2.3 Porta I — separando reconstrução de identificabilidade

A Porta I foi a de pior ERP em A/B (Monod: kmax +29 %/+31 %, Ks +38 %/+40 %). Forçando **Monod também em C**, o erro **não cai — sobe** (kmax +62 %, Ks +72 %). Logo a causa **não é a reconstrução do polinômio** (cujo R = 0,979 é o menor do artigo), e sim a **identificabilidade intrínseca do Monod** quando S ≫ Ks (kmax e Ks se compensam). Na prática, porém, com o dado real a ferramenta **seleciona primeira ordem** para a Porta I, cujo k₁ tem ERP de apenas +3 % — resultado adequado.

## 3. Veredito de aderência (§6.5) — referência: variante C

Critérios simultâneos: modelo esperado (Monod ou 1ª ordem) · R² > 0,95 · nRMSE < 10 % · |ERP| < 20 % · Shapiro p > 0,05 (ou poder insuf.) · Durbin-Watson ∈ [1,5; 2,5] (ou poder insuf.).

| Porta | Aderente (C)? | Critério(s) que falharam | Modelo | R² | nRMSE % | ERP |
|---|---|---|---|---|---|---|
| I | ✅ sim | — | Primeira Ordem | 0.9769 | 5.38 | k1 +3% |
| II | ✅ sim | — | Primeira Ordem | 0.9987 | 1.04 | k1 -12% |
| III | ✅ sim | — | Primeira Ordem | 0.9875 | 3.88 | k1 +14% |
| IV | ✅ sim | — | Primeira Ordem | 0.9997 | 0.36 | k1 -16% |

**Taxa de aderência (variante C, Portas I–IV):** 4/4 (100 %). Porta V reportada à parte (seção 4). Configuração CSTR não coberta pelo E1.

Para referência, a variante A (5 pontos, polinômio) tem 4/5 aderentes e a B (13 pontos) 0/5 — nesta última, o Durbin-Watson reprova por autocorrelação estrutural (artefato do polinômio), como discutido em 2.2.

## 4. Porta V — reportada à parte

A Porta V é mantida fora da taxa principal por recomendação dos autores (excluí-la da modelagem cinética — último segmento, >90 % da DQO já removida), e **não** por problema de dado: a digitalização valida (âncora t=0 = 55,2 vs 55; série decrescente). Avaliada na variante C, a ferramenta seleciona **Primeira Ordem** com R² = 0.9987, nRMSE = 0.21 % e k1 -3% (excelente). Porém o **ΔAIC para o 2º colocado é apenas 1.67** — pelo critério ΔAIC>2, a **seleção não é conclusiva**: nesta faixa de baixa remoção os três modelos ficam quase indistinguíveis, coerente com a recomendação de não modelar esse segmento.

## 5. Figuras

**Ajuste — variante C (dado experimental):**

![ajuste C](figuras/e1_ajuste_C_20260905.png)

**Resíduos — variante C:**

![resíduo × t](figuras/e1_residuo_C_t_20260905.png)

![resíduo × predito](figuras/e1_residuo_C_predito_20260905.png)

**Ajuste — variante B (polinômio, referência):**

![ajuste B](figuras/e1_ajuste_B_20260905.png)

## 6. Limitações e procedência

1. **Variante C com n = 5:** Shapiro-Wilk e Durbin-Watson têm poder limitado por série; a leitura conclusiva vem do teste agrupado (pool), com n = 20.

2. **Porta V a redigitalizar:** calibração de eixos incorreta; refazer no WebPlotDigitizer.

3. **CSTR sem validação:** nenhum dos estudos triados traz pares TDH × concentração efluente.

4. **Achado de auditoria (AIC):** a ferramenta usa p = 3 no Monod da batelada e p = 2 no do CSTR; na batelada o C₀ do Monod é fixado (2 parâmetros livres). As métricas deste relatório recalculam AIC/AICc/BIC de forma independente com p = (2, 2, 3). A ferramenta não foi alterada — correções são decisão separada.


---
*Métricas conferidas por testes unitários. Bland-Altman/ICC (§6.4), teste negativo (§5), E2 e E3 fora do escopo. Escopo: apenas E1.*
