# Digitalização da Figura 2 (Vieira et al., 1997)

Objetivo: substituir as séries reconstruídas de polinômio pelos pontos
experimentais que os autores publicaram. É o que separa "a ferramenta ajusta uma
parábola" de "a ferramenta ajusta dado experimental".

Arquivo já preparado: `Vieira1997_Figura2_600dpi.png` (600 dpi, cinco painéis).
Se precisar da página inteira: `Vieira1997_pagina4_completa.png`.

---

## Ferramenta

**WebPlotDigitizer** — https://automeris.io/WebPlotDigitizer/
Roda no navegador, gratuito, não precisa instalar nem cadastrar.

## Passo a passo (repetir para cada um dos 5 painéis)

1. **File → Load Image**, escolha `Vieira1997_Figura2_600dpi.png`.
2. Selecione **2D (X-Y) Plot** e clique em Align Axes.
3. **Calibração dos eixos** — clique em quatro pontos, nesta ordem:
   - X₁: marca do **0** no eixo t
   - X₂: marca do **12** no eixo t
   - Y₁: a **menor** marca rotulada do eixo S_b
   - Y₂: a **maior** marca rotulada do eixo S_b

   Digite os valores conforme a tabela abaixo. Deixe *Log Scale* desmarcado nos dois eixos.

   | Painel | Porta | X₁ | X₂ | Y₁ | Y₂ |
   |--------|-------|----|----|----|----|
   | (a) | I   | 0 | 12 | 600 | 2100 |
   | (b) | II  | 0 | 12 | 200 | 600  |
   | (c) | III | 0 | 12 | 60  | 210  |
   | (d) | IV  | 0 | 12 | 45  | 105  |
   | (e) | V   | 0 | 12 | 45  | 57   |

4. **Marque só os pontos experimentais** — os círculos pretos cheios. **Não marque
   a linha contínua**: ela é o polinômio ajustado, que já temos. Use o modo manual
   (Add Point), não o automático, porque a curva confunde a detecção.
5. Espere de 5 a 7 pontos por painel, entre t = 0 e t = 12 h.
6. **View Data → Download .CSV**. Salve como `e1_vieira_porta_I_digitalizado.csv`
   e assim por diante.

## Conferência antes de usar

Para cada série, confira duas coisas. Se falhar, a calibração saiu errada:

- O ponto em t ≈ 0 deve bater com a Tabela 1 do artigo: **I = 2090, II = 582,
  III = 206, IV = 108, V = 55** mgDQO/L, com tolerância de uns 5 %.
- Nenhum valor negativo, e a série deve ser monotonicamente decrescente.

### Critérios de calibração do eixo x (adicionados em 2026-09-05)

Os critérios acima só olham o eixo y (âncora em t ≈ 0) e a monotonicidade — não
detectam **compressão/expansão do eixo do tempo**. Foi assim que passou o erro da
Porta I: a digitalização de 04/09 tinha o eixo t comprimido ~7,5 % (último ponto
em 11,20 h em vez de ~12 h), inflando o k₁ na mesma proporção. Dois critérios
novos, que teriam barrado aquela série:

1. **Último ponto da série entre 11,8 e 12,2 h** (o painel vai até t = 12 h).
2. **Cada tempo digitalizado bate com o nominal 0 / 3 / 6 / 9 / 12 h dentro de
   ±0,2 h.**

Aplicados às cinco portas (série vigente em 2026-09-05):

| Porta | t (h) digitalizados | Últ. ∈ [11,8; 12,2] | \|t−nom\| ≤ 0,2 | Passa ambos |
|-------|---------------------|:-------------------:|:--------------:|:-----------:|
| I   | 0,06 · 3,00 · 6,00 · 9,00 · 11,95 | sim | sim | ✅ |
| II  | 0,05 · 2,97 · 6,00 · 8,98 · 12,08 | sim | sim | ✅ |
| III | −0,05 · 2,96 · 5,87 · 8,93 · 11,90 | sim | sim | ✅ |
| IV  | 0,16 · 2,99 · 6,08 · 9,16 · 12,15 | sim | sim | ✅ |
| V   | −0,06 · 2,99 · 6,03 · 9,01 · 12,06 | sim | sim | ✅ |

Retroativamente, a **Porta I de 04/09** reprovava os dois (último ponto 11,20 h;
desvio ao nominal 12 h de 0,80 h) — os critérios pegam o erro que motivou o rerun.

**Observação sobre a Porta V.** Pelos dois critérios de eixo x acima, a Porta V
**passa** — seus tempos estão bem calibrados. Isso não bate com a limitação 2 do
relatório de aderência ("Porta V: calibração de eixos incorreta; refazer"). Ou a
pendência da V é de outra natureza (eixo y / outro motivo) e não é capturada por
estes critérios, ou a rotulação de "eixo incorreto" precisa ser revista. Fica
registrado para decisão — **não** foi resolvido nesta rodada.

## Onde salvar

`data/estudos/digitalizado/` no repositório, um CSV por porta, colunas `t_h` e
`C_mgCOD_L`. Commite os arquivos.

---

## Prompt para o Claude Code

Cole no Claude Code depois de commitar os CSVs.

> Adicione a **variante C** aos datasets do E1: pontos experimentais digitalizados
> da Figura 2 de Vieira et al. (1997), disponíveis em
> `data/estudos/digitalizado/e1_vieira_porta_*.csv` (colunas `t_h`, `C_mgCOD_L`).
>
> Antes de rodar qualquer teste, valide cada série: o ponto de menor t deve estar
> a menos de 5 % dos valores de referência da Tabela 1 (I = 2090, II = 582,
> III = 206, IV = 108, V = 55 mgDQO/L); a série deve ser decrescente e ter entre
> 4 e 10 pontos. Se algo falhar, pare e reporte qual porta e qual checagem — pode
> ser erro de calibração na digitalização.
>
> Rode a mesma bateria da variante A e B sobre a variante C, sem alterar
> `metricas.py` nem `kinetics.py`.
>
> No relatório, acrescente uma **tabela comparativa A × B × C** por porta, com:
> modelo selecionado, ΔAIC para o segundo colocado, R², nRMSE, ERP de cada
> parâmetro, Durbin-Watson e Shapiro-Wilk.
>
> Três pontos de análise que precisam constar:
>
> 1. **A variante C é a única que testa discriminação de verdade.** A e B vêm de um
>    polinômio de 2º grau, que não é nenhum dos três modelos; Monod pode estar
>    vencendo por ter três parâmetros e se dobrar melhor a uma forma que não é a
>    dele. Se em C o modelo vencedor continuar sendo Monod, a hipótese de
>    flexibilidade enfraquece e o resultado ganha força. Se mudar, é achado
>    relevante e precisa ser reportado como tal, não corrigido.
>
> 2. **Durbin-Watson e Shapiro-Wilk só são interpretáveis em C.** Em A e B o
>    resíduo é a diferença determinística entre parábola e modelo cinético, então
>    autocorrelação é artefato de construção. Em C há ruído analítico real e os
>    testes passam a medir o que deveriam. Marque isso explicitamente no relatório
>    e reavalie o critério de aderência plena (§6.5) usando C como referência.
>
> 3. **A Porta I merece atenção separada.** Foi a de pior ERP em A e B. Duas causas
>    possíveis, não excludentes: o polinômio da Porta I tem o menor R do artigo
>    (0,979), então a reconstrução ali é a menos fiel; e k_max e K_s são
>    fortemente correlacionados no ajuste de Monod, o que produz erros no mesmo
>    sentido em ambos. A variante C ajuda a separar as duas — se o ERP cair em C, a
>    causa era a reconstrução. Reporte a conclusão.
>
> Mantenha a Porta V reportada à parte da taxa principal: os autores recomendam
> excluir esse segmento da modelagem cinética.
>
> Escopo: apenas E1. Não abra E2, E3, §5 ou §6.4.

---

## Tempo estimado

Uns 15 minutos por painel na primeira vez, caindo para 8 nos seguintes. No total,
de 45 minutos a 1 hora para os cinco.

Se o tempo apertar, digitalize só as portas **I e II**. A I porque é o caso
problemático, e a II porque é a de melhor ajuste — juntas já permitem comparar A,
B e C e sustentar a discussão. As outras três entram como continuidade.
