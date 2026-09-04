# Dados extraídos dos estudos — base para os testes de aderência

Ferramenta sob teste: identificação automática de modelos cinéticos
(ordem zero, primeira ordem, Monod) em reatores batelada e CSTR.

Status: **3 de 10 estudos**. Os 7 restantes ainda precisam ser levantados
(ver `PROTOCOLO_BUSCA.md`).

---

## Resumo da triagem

| # | Estudo | Série temporal? | Parâmetros de referência? | Uso no teste |
|---|--------|-----------------|---------------------------|--------------|
| E1 | Vieira, Zaiat & Foresti (1997) | Sim (via polinômios) | Sim (Monod + 1ª ordem) | **Teste completo** |
| E2 | Roveroto et al. (2021) | Não no texto | Sim (1ª ordem, 3 valores) | Comparação de k apenas |
| E3 | Vuitik et al. (2019) | Não no texto | Sim, mas de modelos não implementados | Teste negativo / limitação |

---

## E1 — Vieira, Zaiat & Foresti (1997)

> VIEIRA, L. G. T.; ZAIAT, M.; FORESTI, E. Intrinsic kinetic parameters of
> substrate utilization by anaerobic sludge along the horizontal-flow anaerobic
> immobilized sludge (HAIS) reactor. *Environmental Technology*, v. 18, n. 9,
> p. 953–957, 1997. DOI: 10.1080/09593331808616615

**Por que é o melhor caso.** Cinco ensaios independentes em batelada, substrato
sintético à base de glicose, DQO monitorada de 0 a 12 h, com amostragem a cada
3 h. Os autores ajustaram Monod E primeira ordem — exatamente dois dos três
modelos da ferramenta — e publicaram os parâmetros. É a única fonte das três que
permite o teste fechado: reconstruir a série, rodar a ferramenta, comparar os
parâmetros estimados com os do artigo.

**Condições experimentais**
- Frascos de 125 mL, incubadora shaker a 250 rpm, 30 °C, N₂ (anaerobiose)
- Reator HAIS de bancada, 5 pontos de amostragem ao longo de L/D = 0,3 / 4 / 8 / 12 / 16
- Duração 12 h; amostras em duplicata a cada 3 h → **t = 0, 3, 6, 9, 12 h**
- Biomassa X = 848 a 1052 mg VSS/L; média **912 ± 102 mg VSS/L**
- Resistência à transferência de massa desprezível (φ_obs < 0,3) → parâmetros intrínsecos

**Séries de concentração (Tabela 2 do artigo).** Polinômios de 2º grau ajustados
pelos autores aos perfis experimentais de DQO. S_b em mgDQO/L, t em h.

| Porta | Polinômio S_b(t) | R |
|-------|------------------|---|
| I   | `2.206*t**2 - 135.016*t + 2166.612` | 0,979 |
| II  | `0.460*t**2 - 32.549*t + 576.000`   | 0,999 |
| III | `0.255*t**2 - 14.362*t + 202.208`   | 0,993 |
| IV  | `0.077*t**2 - 5.743*t + 107.537`    | 0,999 |
| V   | `0.003*t**2 - 0.801*t + 55.056`     | 0,998 |

Concentrações de partida em regime permanente (Tabela 1): I = 2090, II = 582,
III = 206, IV = 108, V = 55 mgDQO/L. Servem para conferir se S_b(0) do polinômio
é coerente.

**Parâmetros de referência — Monod (Tabela 4)**

| Porta | K_s (mgDQO/L) | r_max (mgDQO·mgVSS⁻¹·h⁻¹) | R |
|-------|---------------|---------------------------|---|
| I   | 1221 | 0,201 | 0,977 |
| II  | 394  | 0,061 | 0,999 |
| III | 131  | 0,028 | 0,976 |
| IV  | 75   | 0,011 | 0,999 |
| V   | 49   | 0,002 | 0,998 |

**Parâmetros de referência — primeira ordem (Tabela 5)**

| Porta | K₁ × 10⁵ (L·mgVSS⁻¹·h⁻¹) | R |
|-------|--------------------------|---|
| I   | 8,94 | 0,977 |
| II  | 8,60 | 0,999 |
| III | 8,03 | 0,977 |
| IV  | 7,03 | 0,999 |
| V   | 1,51 | 0,990 |

**Conversão de unidades — atenção.** Os parâmetros do artigo são *específicos*
(por mg de VSS). A ferramenta trabalha em base volumétrica. Multiplicar por
X = 912 mg VSS/L:

| Porta | k_max esperado (mgDQO·L⁻¹·h⁻¹) | k₁ esperado (h⁻¹) | K_s esperado (mgDQO/L) |
|-------|-------------------------------|-------------------|------------------------|
| I   | 183,3 | 0,0815 | 1221 |
| II  | 55,6  | 0,0784 | 394  |
| III | 25,5  | 0,0732 | 131  |
| IV  | 10,0  | 0,0641 | 75   |
| V   | 1,8   | 0,0138 | 49   |

Como X varia de 848 a 1052 mg VSS/L, a faixa aceitável de k_max e k₁ é de
aproximadamente ±15 % em torno dos valores acima. Isso define a tolerância do
teste de aderência para esses parâmetros.

**Qual modelo a ferramenta deveria escolher.** O artigo relata razão S_b/K_s
entre 1,12 e 1,71 — ou seja, concentração da mesma ordem de K_s. Nessa faixa
Monod não degenera nem em ordem zero nem em primeira ordem, então há discriminação
real entre os modelos. Os autores concluem que Monod representa melhor o
processo, mas que primeira ordem é adequada para simulação nas portas I a IV
(>90 % da DQO removida). **Expectativa: Monod ou primeira ordem vencendo, ordem
zero perdendo claramente.** Se a ferramenta escolher ordem zero, é falha.

**Ressalva metodológica que precisa constar no relatório.** Reconstruir a série a
partir do polinômio publicado não é o mesmo que usar os pontos experimentais
originais: o polinômio já é um ajuste, então parte do ruído analítico foi
removida. Isso torna o teste mais favorável à ferramenta do que a realidade.
Para elevar o rigor, digitalizar os pontos da Figura 2 do artigo (WebPlotDigitizer
ou equivalente) e usá-los no lugar dos polinômios. **Recomendado fazer os dois e
comparar.**

---

## E2 — Roveroto et al. (2021)

> ROVEROTO, G. P.; TELES, J. C.; VUITIK, G. A.; BATISTA, J. S. S.; BARANA, A. C.
> Craft brewery wastewater treatment: a fixed-bed single-batch reactor with
> intermittent aeration to remove COD and TN. *Brazilian Archives of Biology and
> Technology*, v. 64, e21200613, 2021. DOI: 10.1590/1678-4324-75years-2021200613

**O que serve.** Ensaios cinéticos em batelada de 4 h, efluente real de
cervejaria artesanal, com três condições de aeração. Os autores testaram ordem
zero, primeira e segunda ordem — dois dos três coincidem com a ferramenta.
Concluíram por primeira ordem.

| Ciclo (aerado/anóxico) | k_DQO (h⁻¹) | k_NT (h⁻¹) |
|------------------------|-------------|------------|
| 3 h / 1 h | 0,1774 | 0,1723 |
| 2 h / 2 h | 0,1203 | 0,1176 |
| 1 h / 3 h | 0,0898 | 0,0884 |

DQO afluente média: 2374 mg/L. DQO efluente: 209 ± 28 a 1129 ± 3 mg/L.
Eficiência de remoção: 48 % a 92 %.

**Limitação.** O artigo não traz tabela de concentração versus tempo — a Figura 5
plota taxa de reação contra concentração, não concentração contra tempo. Para
gerar série temporal é preciso **digitalizar a Figura 5** e reintegrar, ou tratar
este estudo apenas como comparação de constante: rodar a ferramenta sobre a série
digitalizada e verificar se k₁ estimado cai perto de 0,1774 h⁻¹.

**Não reconstruir a série a partir de C₀ e k.** Isso geraria dado sintético e a
aderência seria trivialmente perfeita — o mesmo vício do conjunto CSTR atual.

---

## E3 — Vuitik et al. (2019)

> VUITIK, G. A.; FUESS, L. T.; DEL NERY, V.; BAÑARES-ALCÁNTARA, R.; PIRES, E. C.
> Effects of recirculation in anaerobic baffled reactors. *Journal of Water
> Process Engineering*, v. 28, p. 36–44, 2019. DOI: 10.1016/j.jwpe.2018.12.013

**Achado importante — e desconfortável.** Este artigo, do seu próprio orientador,
ajustou vinhaça de cana em reator anaeróbio compartimentado (ABR) e concluiu por
modelos que **a ferramenta não implementa**:

| Compartimento | Modelo vencedor | Parâmetros |
|---------------|-----------------|------------|
| B1 | Inibição por excesso de substrato (Andrews) | r_max = 9,12 mgDQO·mgVSS⁻¹·L⁻¹·d⁻¹; K_s = 11980 mgDQO/L; K_i = 8874 mgDQO/L; C_res = 2362 mgDQO/L |
| B2 | Primeira ordem com residual | k = 4,1 × 10⁻⁴ |
| B3 | Primeira ordem com residual | k = 4,6 × 10⁻⁴ |
| B4 | Primeira ordem com residual | k = 2,6 × 10⁻⁴ |

Ajuste global alternativo relatado: r_max = 9,12; K_s = 17141 mgDQO/L;
K_i = 9985 mgDQO/L.

Difusividade efetiva da vinhaça em grânulos: D_e = (1,26 ± 0,20) × 10⁻⁵ cm²/s.
Decaimento de DQO ajustado: `C = 13961,51 + 1060,65*exp(-t/17,58)` — note a
assíntota em ~13962 mg/L, que é justamente o residual.

**Como usar isso.** Não como prova de eficácia, mas como **teste negativo
deliberado**: alimentar a ferramenta com dados que seguem primeira ordem com
residual e verificar o que ela faz. O comportamento esperado é que ela force um
dos três modelos disponíveis e produza R² mediano — o que demonstra, de forma
honesta, o limite de aplicabilidade. Um trabalho que mostra onde a própria
ferramenta falha é mais convincente que um que só mostra acertos.

**Consequência para o desenvolvimento.** Dois dos três artigos apontam para
"primeira ordem com residual" (C = C_res + (C₀ − C_res)·e^(−k·t)). É um modelo de
três parâmetros, de implementação trivial no código existente, e claramente
relevante para efluentes reais recalcitrantes. Vale considerar acrescentá-lo
antes de rodar a bateria completa — pode transformar um resultado morno em um
resultado forte.

---

## Lacunas a preencher

1. **7 estudos adicionais** — critérios em `PROTOCOLO_BUSCA.md`.
2. **Digitalização** da Figura 2 de Vieira (5 séries) e da Figura 5 de Roveroto.
3. **Instruções do professor** sobre o teste de aderência — ainda não recebidas.
4. **Dados de CSTR reais** — nenhum dos três estudos traz pares TDH × concentração
   efluente em regime permanente. Essa configuração da ferramenta segue sem
   validação experimental. Priorizar na busca.