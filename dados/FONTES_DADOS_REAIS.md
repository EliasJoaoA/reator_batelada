# Fontes de dados reais para validação (Fig. 9)

> Objetivo: alimentar o app com **dados experimentais reais** e mostrar que ele
> identifica o modelo cinético correto. O app ajusta **concentração decrescente**:
> - Batelada: `Tempo (h)` × `Concentração (mg/L)` — modelos ordem zero / 1ª ordem / Monod.
> - CSTR: `TDH` × `Concentração (C)` efluente, com C₀ afluente.

## ⚠️ Achado importante da pesquisa
Na esmagadora maioria dos artigos, os **pontos brutos (C×t) estão em FIGURAS**, não
em tabelas. O que fica tabulado é só **C₀ e as constantes ajustadas** (k, μmax, Ks…).
Portanto, para obter dados reais há dois caminhos:
1. **Digitalizar a figura** de um artigo aberto com o [WebPlotDigitizer](https://apps.automeris.io/wpd/)
   (prática aceita e comum em IC). → me mande o print da figura que eu digitalizo e gero o CSV.
2. Usar **exemplos tabulados de livro-texto** (melhor citação para uma IC brasileira).

---

## A) Batelada — degradação/decaimento (C decrescente × tempo)

| Fonte (aberta) | O que tem | Formato | Uso |
|---|---|---|---|
| Kotresha & Vidyasagar / **Cupriavidus taiwanesis 187**, PMC3100844 | Fenol 100–500 mg/L vs tempo; Haldane μmax=0,416 h⁻¹, Ks=10,87 mg/L, Ki=341 mg/L (r²=0,9249) | Curva C×t na **Fig.1** (digitalizar) | Monod/Haldane |
| **TE–g–C₃N₄**, Sci. Reports s41598-024-52688-y (PMC10821873) | Degradação de corantes, C₀=10 ppm, pseudo-1ª ordem | C/C₀×t na **Fig.7** (digitalizar) | 1ª ordem |
| **Co:WO₃ / Acid Blue 74**, PMC10839801 | C₀=20 ppm; k=0,046 min⁻¹; R²=0,9915 | ln(C/C₀)×t na **Fig.12** (digitalizar) | 1ª ordem |
| MDPI *Processes* **9(1):133** e **8(6):721** | Fenol/p-cresol, **batelada E contínuo** com *P. putida* | Figuras (site bloqueia robô; baixar manual) | 1ª ordem / Monod + CSTR |

**Livro-texto (melhor para citar):**
- Sawyer, McCarty & Parkin — *Chemistry for Environmental Engineering* (exemplos BOD × tempo).
- von Sperling — *Princípios do Tratamento Biológico de Águas Residuárias* (UFMG) — **referência brasileira**, tem dados cinéticos tabulados. Ideal para IC na UEPG.
- Fogler — *Elements of Chemical Reaction Engineering* (tabelas C×t p/ determinação de ordem).

## B) CSTR / chemostat (TDH × C efluente)

| Fonte | O que tem | Observação |
|---|---|---|
| Herbert, Elsworth & Telling (1956), *J. Gen. Microbiol.* 14:601 | Dados clássicos D × substrato residual (chemostat) | TDH = 1/D; C = substrato residual; C₀ = alimentação |
| Eng. LibreTexts **6.3 Bacterial Chemostat** | Exemplo resolvido com números | Bom para montar caso didático |
| MDPI *Processes* 9(1):133 / 8(6):721 | Fenol em CSTR (steady-state) | Converter vazão→TDH |

> No chemostat: **TDH = 1/D**, **C = substrato residual no efluente**, **C₀ = concentração da alimentação**.

---

## Parâmetros "verdade" já extraídos (para conferir a saída do app)
- Fenol / *C. taiwanesis* 187 (Haldane): μmax=0,416 h⁻¹ · Ks=10,87 mg/L · Ki=341 mg/L.
- Corante / Co:WO₃ (1ª ordem): C₀=20 mg/L · k=0,046 min⁻¹ · R²=0,9915.
- Corantes / g-C₃N₄ (1ª ordem): C₀=10 mg/L.

## Próximo passo sugerido
Escolha 1 figura da tabela A (recomendo a **Fig.12 do Co:WO₃**, decaimento limpo de 1ª ordem)
e me mande o print — eu digitalizo e devolvo o CSV pronto (`Tempo,Concentração`) para
carregar no app e gerar a Fig. 9 com dado real.
