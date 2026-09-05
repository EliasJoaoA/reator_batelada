"""Gera as quatro figuras do E1 para o relatório final do PIBIC (impressão P&B).

NÃO recalcula nada por caminho novo: usa o mesmo `avaliar_serie`
(tests.aderencia.avaliacao) e `KineticModels.fit_all` (kinetics) que geraram
`resultados/aderencia_20260904.md`. Não altera metricas.py nem kinetics.py.

Escopo: Portas I–IV apenas (Porta V fica fora de todas as figuras).

Figuras (em figuras/, 300 dpi, sem título embutido, escala de cinza legível):
  1. e1_ajuste_C_<data>.png       — ajuste variante C (digitalizada), 4 painéis, 3 modelos
  2. e1_residuo_C_t_<data>.png     — resíduo × tempo, variante C, modelo selecionado
  3. e1_residuo_C_predito_<data>.png — resíduo × predito, variante C, modelo selecionado
  4. e1_ajuste_B_<data>.png        — ajuste variante B (polinômio), 4 painéis, 3 modelos

Cada figura grava um CSV irmão com os valores efetivamente plotados.
Uso: ./venv/bin/python scripts/gerar_figuras_e1.py
"""
import csv
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.integrate import solve_ivp

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from kinetics import KineticModels
from tests.aderencia.avaliacao import avaliar_serie
from tests.aderencia import datasets as ds

FIG = RAIZ / "figuras"
DATA = "20260905"                 # rerun com Porta I redigitalizada
PORTAS = ds.PORTAS_C              # I, II, III, IV (Porta V fora, de propósito)
MODELOS = ["zero_order", "first_order", "monod"]

# Marcador fixo por MODELO (identifica o modelo, robusto em P&B).
MARCADOR = {"zero_order": "s", "first_order": "^", "monod": "D"}
# Cor auxiliar (existe, mas nunca é a única diferença — estilo+marcador bastam em P&B).
COR_SEL = "#000000"
COR_OUTROS = ["#c1121f", "#1f4e79"]   # atribuídas na ordem fixa dos não-selecionados


def curva_modelo(mod, params, t_grid):
    """Reavalia o modelo JÁ AJUSTADO (mesmos parâmetros do fit_all) num grid denso.
    Não reajusta nada; só desenha a curva contínua entre os pontos."""
    if mod == "zero_order":
        return params["C0"] - params["k0"] * t_grid
    if mod == "first_order":
        return params["C0"] * np.exp(-params["k1"] * t_grid)
    if mod == "monod":
        kmax, Ks = params["kmax"], params["Ks"]
        ode = lambda t, C: (-kmax * C / (Ks + C)) if C > 0 else 0.0
        sol = solve_ivp(ode, [t_grid[0], t_grid[-1]], [params["C0"]],
                        t_eval=t_grid, method="RK45")
        return sol.y[0]
    raise ValueError(mod)


def coletar(variante):
    """Para cada porta: série, modelo selecionado, R², C_pred por modelo (nos pontos)
    e parâmetros ajustados. Cruza fit_all com avaliar_serie e garante coerência."""
    out = {}
    for p in PORTAS:
        aval = avaliar_serie(p, variante)          # mesma fonte da tabela do relatório
        sel = aval["selecionado"]
        r2 = aval["metricas"][sel]["r2"]
        t = np.array(aval["t"]); C = np.array(aval["C"])
        res = KineticModels(t, C).fit_all()        # mesmo caminho de fit do relatório
        c_pred_pts = {m: np.asarray(res[m]["C_pred"], float) for m in MODELOS}
        params = {m: res[m]["params"] for m in MODELOS}
        # coerência: resíduo do selecionado (avaliar_serie) == C - C_pred[sel] (fit_all)
        resid_sel = np.array(aval["residuo"]["residuos"])
        assert np.allclose(resid_sel, C - c_pred_pts[sel], atol=1e-6), \
            f"Resíduo do selecionado divergiu em {p}/{variante}"
        out[p] = {"t": t, "C": C, "sel": sel, "r2": r2,
                  "c_pred_pts": c_pred_pts, "params": params,
                  "resid_sel": resid_sel}
    return out


def estilos(sel):
    """linestyle por seleção (selecionado=cheio; outros=tracejado/pontilhado, ordem fixa)."""
    est = {sel: {"ls": "-", "lw": 2.4, "cor": COR_SEL}}
    outros = [m for m in MODELOS if m != sel]
    for i, m in enumerate(outros):
        est[m] = {"ls": ["--", ":"][i], "lw": 1.6, "cor": COR_OUTROS[i]}
    return est


def fig_ajuste(dados, variante, rotulo_dados, arquivo):
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 6.6))
    axs = axs.ravel()
    handles = None
    for ax, p in zip(axs, PORTAS):
        d = dados[p]; sel = d["sel"]; est = estilos(sel)
        t, C = d["t"], d["C"]
        tg = np.linspace(t.min(), t.max(), 200)
        # curvas dos três modelos (eixo y independente por painel: sharey desligado)
        for m in MODELOS:
            y = curva_modelo(m, d["params"][m], tg)
            mk = max(len(tg) // 7, 1)
            ax.plot(tg, y, ls=est[m]["ls"], lw=est[m]["lw"], color=est[m]["cor"],
                    marker=MARCADOR[m], markevery=mk, markersize=5,
                    markerfacecolor=est[m]["cor"], markeredgecolor=est[m]["cor"],
                    label=ds.NOME_PT[m], zorder=2)
        # pontos observados por cima
        ax.scatter(t, C, s=55, facecolor="white", edgecolor="black",
                   linewidth=1.3, zorder=5, label=rotulo_dados)
        ax.set_title(f"Porta {p}", fontsize=12, fontweight="bold")
        ax.set_xlabel("Tempo (h)", fontsize=11)
        ax.set_ylabel("DQO (mg/L)", fontsize=11)
        ax.tick_params(labelsize=9)
        ax.grid(alpha=0.3)
        ax.annotate(f"{ds.NOME_PT[sel]}\n$R^2$ = {d['r2']:.4f}",
                    xy=(0.97, 0.95), xycoords="axes fraction",
                    ha="right", va="top", fontsize=9,
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9))
        if handles is None:
            h, l = ax.get_legend_handles_labels()
            handles = list(zip(l, h))
    # legenda única (dados + 3 modelos), fora dos painéis
    labels = [l for l, _ in handles]; hs = [h for _, h in handles]
    fig.legend(hs, labels, loc="lower center", ncol=4, fontsize=10,
               frameon=True, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(FIG / arquivo, dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_residuo(dados, contra, arquivo):
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 6.6))
    axs = axs.ravel()
    for ax, p in zip(axs, PORTAS):
        d = dados[p]; sel = d["sel"]
        e = d["resid_sel"]
        x = d["t"] if contra == "t" else d["c_pred_pts"][sel]
        ax.axhline(0, color="black", lw=1, zorder=1)
        ax.scatter(x, e, s=55, facecolor="white", edgecolor="black",
                   linewidth=1.3, marker=MARCADOR[sel], zorder=3)
        ax.set_title(f"Porta {p}", fontsize=12, fontweight="bold")
        ax.set_xlabel("Tempo (h)" if contra == "t" else "Valor predito (mg/L)", fontsize=11)
        ax.set_ylabel("Resíduo (mg/L)", fontsize=11)
        ax.tick_params(labelsize=9)
        ax.grid(alpha=0.3)
        # headroom no topo para a anotação NÃO cobrir nenhum ponto (inclui o zero)
        ymin, ymax = min(e.min(), 0.0), max(e.max(), 0.0)
        rng = (ymax - ymin) or 1.0
        ax.set_ylim(ymin - 0.12 * rng, ymax + 0.42 * rng)
        ax.annotate(f"{ds.NOME_PT[sel]}\n$R^2$ = {d['r2']:.4f}",
                    xy=(0.97, 0.96), xycoords="axes fraction",
                    ha="right", va="top", fontsize=9,
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9))
    fig.tight_layout()
    fig.savefig(FIG / arquivo, dpi=300, bbox_inches="tight")
    plt.close(fig)


def csv_ajuste(dados, arquivo):
    with open(FIG / arquivo, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["porta", "t", "C_obs",
                    "C_pred_zero_order", "C_pred_first_order", "C_pred_monod",
                    "modelo_selecionado", "residuo_selecionado"])
        for p in PORTAS:
            d = dados[p]
            for i, t in enumerate(d["t"]):
                w.writerow([p, f"{t:.4f}", f"{d['C'][i]:.4f}",
                            f"{d['c_pred_pts']['zero_order'][i]:.4f}",
                            f"{d['c_pred_pts']['first_order'][i]:.4f}",
                            f"{d['c_pred_pts']['monod'][i]:.4f}",
                            ds.NOME_PT[d["sel"]], f"{d['resid_sel'][i]:.4f}"])


def csv_residuo(dados, arquivo):
    with open(FIG / arquivo, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["porta", "t", "C_predito_selecionado", "residuo", "modelo_selecionado"])
        for p in PORTAS:
            d = dados[p]; sel = d["sel"]
            for i, t in enumerate(d["t"]):
                w.writerow([p, f"{t:.4f}", f"{d['c_pred_pts'][sel][i]:.4f}",
                            f"{d['resid_sel'][i]:.4f}", ds.NOME_PT[sel]])


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    dC = coletar("C")
    dB = coletar("B")

    fig_ajuste(dC, "C", "Dados experimentais (digitalizado)", f"e1_ajuste_C_{DATA}.png")
    fig_residuo(dC, "t", f"e1_residuo_C_t_{DATA}.png")
    fig_residuo(dC, "predito", f"e1_residuo_C_predito_{DATA}.png")
    fig_ajuste(dB, "B", "Série do polinômio", f"e1_ajuste_B_{DATA}.png")

    csv_ajuste(dC, f"e1_ajuste_C_{DATA}.csv")
    csv_residuo(dC, f"e1_residuo_C_t_{DATA}.csv")
    csv_residuo(dC, f"e1_residuo_C_predito_{DATA}.csv")
    csv_ajuste(dB, f"e1_ajuste_B_{DATA}.csv")

    # ---------------- verificação exigida ----------------
    print("=== Verificação ===")
    print(f"(a) Portas nas figuras: {PORTAS}  → Porta V presente? "
          f"{'SIM (ERRO)' if 'V' in PORTAS else 'não ✅'}")
    tabela = {"C": {"I": 0.9769, "II": 0.9987, "III": 0.9875, "IV": 0.9997},
              "B": {"I": 1.0, "II": 1.0, "III": 1.0, "IV": 1.0}}
    for var, dd in (("C", dC), ("B", dB)):
        for p in PORTAS:
            r2 = dd[p]["r2"]; ok = abs(r2 - tabela[var][p]) < 5e-5
            print(f"(b) {var} Porta {p}: R²={r2:.4f} vs tabela {tabela[var][p]:.4f} "
                  f"{'✅' if ok else '❌ DIVERGE'}")
    sel_C = {p: dC[p]["sel"] for p in PORTAS}
    sel_B = {p: dB[p]["sel"] for p in PORTAS}
    print(f"(c) C traço cheio = primeira ordem nas 4? "
          f"{'✅' if all(v == 'first_order' for v in sel_C.values()) else '❌'}  {sel_C}")
    print(f"    B traço cheio = Monod nas 4? "
          f"{'✅' if all(v == 'monod' for v in sel_B.values()) else '❌'}  {sel_B}")
    print("Figuras e CSVs gravados em figuras/.")


if __name__ == "__main__":
    main()
