# Textos para o relatório (prontos para colar)

> Versão **honesta**: não há ensaios laboratoriais próprios nem série experimental
> real concluída. Portanto a validação é registrada como **em andamento** e os
> testes são **sintéticos / derivados da literatura**.

---

## 1) Origem dos dados (parágrafo — substitui o 1º bloco amarelo)

Na presente etapa, a ferramenta foi avaliada com conjuntos de dados **sintéticos**,
gerados computacionalmente para reproduzir os três comportamentos cinéticos
contemplados pelo aplicativo (ordem zero, primeira ordem e modelo de Monod), e com um
conjunto de **teste derivado de constantes cinéticas reportadas na literatura**. Não
foram utilizados dados de ensaios laboratoriais próprios; a validação com séries
experimentais reais — obtidas em bancada ou extraídas da literatura — permanece em
andamento (ver seção *Validação com dados experimentais*). O substrato foi
representado de forma genérica pela concentração do poluente (mg/L), análoga à DQO em
sistemas de tratamento biológico. Para o **Reator Batelada**, cada conjunto contém 11
pontos amostrados entre 0 e 12 h (intervalos de 1 h até 8 h e, em seguida, em 10 e
12 h), concentração inicial de aproximadamente 100 mg/L e ruído gaussiano
(σ ≈ 2 mg/L) adicionado para emular a incerteza analítica. Para o **Reator de Mistura
Completa (CSTR)**, empregou-se um conjunto de 6 pontos, com tempos de detenção
hidráulica (TDH) de 2 a 12 h (passo de 2 h), concentração afluente C₀ = 100 mg/L e
concentrações efluentes correspondentes a uma cinética de primeira ordem com
k₁ = 0,2 h⁻¹.

---

## 2) Coerência texto × Tabela 1 × Figuras 4, 5 e 8 (nota do 2º bloco)

Nos dois cenários avaliados o modelo selecionado automaticamente pelo menor AIC foi o
de **primeira ordem**, em concordância com o comportamento imposto aos dados. No
Reator Batelada (dados de exemplo do tipo "Primeira Ordem") o modelo de primeira ordem
apresentou o melhor ajuste (Figuras 4 e 5); no CSTR, com dados de primeira ordem, o
mesmo modelo foi destacado (Figura 8), **corrigindo a divergência da versão parcial**,
na qual a figura exibia "Ordem Zero" enquanto o texto indicava "Primeira Ordem" — a
diferença decorria de o conjunto anterior não corresponder a uma cinética de primeira
ordem.

> ✅ **Semente fixada.** `load_sample_data(sample_type, seed=42)` agora usa um RNG com
> semente fixa (`np.random.default_rng(42)`), de modo que os dados de exemplo e, portanto,
> R², RMSE e AIC são **reprodutíveis** — mesmos valores a cada execução. As figuras foram
> recapturadas com essa semente; a Tabela 1 abaixo é a definitiva e coerente com as
> Figuras 4 e 5. (Reprodutibilidade verificada: duas execuções independentes → valores idênticos.)

**Tabela 1 — Reator Batelada (dados de exemplo "Primeira Ordem", semente = 42):**

| Modelo | R² | RMSE | AIC |
|---|---|---|---|
| Ordem Zero | 0,7880 | 13,84 | 61,81 |
| **Primeira Ordem** (selecionado) | **0,9965** | **1,78** | **16,66** |
| Monod | 0,9901 | 3,00 | 30,14 |

CSTR (Figura 8): Ordem Zero 0,9353 / 0,87 / 2,31 · **Primeira Ordem 1,0000 / 0,00 /
−87,21** · Monod 1,0000 / 0,00 / −86,80.

---

## 3) Validação com dados experimentais (subseção — versão "em andamento")

**Validação com dados experimentais**

A validação da ferramenta com dados experimentais reais encontra-se **em andamento** e
não foi concluída a tempo desta versão do relatório. Até o momento, a verificação do
aplicativo restringiu-se a conjuntos sintéticos e a um caso de teste derivado de
parâmetros da literatura, os quais confirmaram o correto funcionamento do fluxo de
ajuste, da seleção automática de modelo pelo critério de AIC e da exportação de
resultados. Para a etapa final, prevê-se a aplicação da ferramenta a séries temporais
de concentração de substrato (por exemplo, DQO) obtidas em ensaios de bancada e/ou
extraídas de estudos publicados, seguida da comparação entre R², RMSE e AIC dos três
modelos e do confronto dos parâmetros estimados (k₀, k₁, μmax, Ks) com valores de
referência. Registra-se, portanto, como principal **limitação** do presente trabalho a
ausência de validação com dados experimentais reais, a qual constitui o encaminhamento
prioritário para a continuidade da pesquisa.

---

## 3-alt) Esqueleto — SOMENTE se você tiver rodado um ensaio real

**Validação com dados experimentais**

(i) O ensaio consistiu em [descrever: substrato = DQO/fenol/…, matriz, C₀, condições:
T, pH, biomassa], monitorando-se [N] pontos entre [t_i] e [t_f], com intervalo de
amostragem de [Δt]. (ii) Os resultados do ajuste automático são apresentados na Tabela
[X]:

| Modelo | R² | RMSE | AIC | Selecionado |
|---|---|---|---|---|
| Ordem Zero | … | … | … | |
| Primeira Ordem | … | … | … | |
| Monod | … | … | … | |

(iii) A Figura [Y] mostra o ajuste correspondente. (iv) O modelo selecionado foi
[modelo], coerente/divergente com o esperado para [substrato] na faixa de [C₀]
ensaiada; os parâmetros estimados ([k/μmax/Ks]) situam-se [dentro/fora] da faixa
reportada por [referência].

---

## 4) Revisão das REFERÊNCIAS (conferir antes de entregar)

**Reais / padrão (podem ficar, confira formatação ABNT):**
- GRADY; DAIGGER; LOVE; FILIPE. *Biological Wastewater Treatment*, 3. ed., CRC Press, 2011. ✔
- METCALF & EDDY (Tchobanoglous et al.). *Wastewater Engineering*, 5. ed., McGraw-Hill, 2016. ✔
- SPERLING, M. von. *Introdução à qualidade das águas...*, 3. ed., UFMG, 2007. ✔
- VIRTANEN, P. et al. SciPy 1.0. *Nature Methods*, v. 17, p. 261–272, 2020. ✔ (correta)

**⚠️ NÃO consegui verificar a existência destas — risco de citação inexistente. Confirme no original (DOI) ou substitua:**
- JIMÉNEZ; SERRANO; CUEVAS. *Environmental Modelling & Software*, v. 119, p. 229–238, 2019. ❓
- MOREIRA; REZENDE; BARROS. *Eng. Sanit. Ambient.*, v. 27, n. 1, p. 143–151, 2022. ❓
- SILVA; OLIVEIRA; LIMA. *Eng. Sanit. Ambient.*, v. 25, n. 2, p. 211–222, 2020. ❓

> Se essas três não puderem ser confirmadas nos originais, **remova-as** — citar
> referência não verificada compromete a integridade do relatório.

**Sugestões reais para eventualmente substituir/complementar** (usadas na pesquisa de dados):
- von SPERLING, M. *Princípios do tratamento biológico de águas residuárias*. UFMG.
- Artigos de biodegradação de fenol / fotocatálise citados em `FONTES_DADOS_REAIS.md`.
