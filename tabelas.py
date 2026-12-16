"""Tabelas e trechos de código do estudo como PNG (o import do Medium descarta <table> e achata <pre>). Números de resultado.txt."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent / "site" / "graficos"
TABELAS = {
    "t1_margem": [
        ["Saque em", "Chega (real)", "Chega (fórmula)", "Retorno por R$ 1"],
        ["1,01x", "96,02%", "96,00%", "−3,0%"], ["1,5x", "64,51%", "64,43%", "−3,4%"],
        ["2x", "48,32%", "48,24%", "−3,5%"], ["10x", "9,66%", "9,61%", "−3,9%"], ["1000x", "0,097%", "0,096%", "−4,0%"]],
    "t2_jogadores": [
        ["", "Martingale", "Aposta fixa (R$ 0,10)"],
        ["Terminaram no lucro", "69,5%", "20,3%"], ["Quebraram", "30,2%", "0%"],
        ["Resultado mediano", "+R$ 23,40", "−R$ 1,80"], ["Resultado médio", "−R$ 8,14", "−R$ 1,76"],
        ["Volume apostado", "R$ 231 milhões", "R$ 50 milhões"], ["Lucro da casa ÷ volume", "3,52%", "3,51%"]],
    "t3_casa": [
        ["Cenário", "Casas que quebraram"],
        ["Sem margem, sem teto (jogo justo)", "92%"], ["Sem margem, teto de R$ 10 mil por aposta", "86%"],
        ["Com margem, sem teto", "36%"], ["Com margem e teto de R$ 10 mil por aposta", "3,5%"]],
    "t4_formula": [
        ["Teto por aposta", "μ / rodada", "σ / rodada", "Quebra (fórmula)", "Quebra (simulado)", "Banca p/ 0,1%"],
        ["Sem teto", "R$ 545", "R$ 32.956", "36,7%", "36,2%", "R$ 6,9 mi"],
        ["R$ 100 mil", "R$ 523", "R$ 19.876", "7,1%", "7,5%", "R$ 2,6 mi"],
        ["R$ 10 mil", "R$ 534", "R$ 17.834", "3,5%", "5,1%", "R$ 2,1 mi"],
        ["R$ 1 mil", "R$ 526", "R$ 16.171", "1,8%", "2,1%", "R$ 1,7 mi"]],
}

for nome, linhas in TABELAS.items():
    fig, ax = plt.subplots(figsize=(9, 0.45 * len(linhas) + 0.2))
    ax.axis("off")
    t = ax.table(cellText=linhas[1:], colLabels=linhas[0], loc="center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(12); t.scale(1, 1.6); t.auto_set_column_width(range(len(linhas[0])))
    for (r, c), cel in t.get_celld().items():
        cel.set_edgecolor("#dddddd")
        if r == 0: cel.set_text_props(weight="bold"); cel.set_facecolor("#f2f2f2")
    fig.savefig(OUT / f"{nome}.png", dpi=150, bbox_inches="tight", pad_inches=0.1); plt.close(fig)
    print(nome, "|".join(" / ".join(l) for l in linhas))   # alt text

CODIGO = {
    "c1_errata": "if alvo >= i:   # errado: conta vitória quando o foguete CAI antes de 2x\n"
                 "if i >= alvo:   # certo: ganha quando o foguete CHEGA em 2x",
    "c2_formula": "if int(h, 16) % 33 == 0:\n"
                  "    return 1.0                              # 1 em cada 33 rodadas explode na hora\n"
                  "h = int(h[:13], 16)\n"
                  "return ((100 * e - h) // (e - h)) / 100.0   # arredonda PARA BAIXO",
}
for nome, txt in CODIGO.items():
    fig = plt.figure(figsize=(9, 0.32 * (txt.count("\n") + 1) + 0.3))
    fig.patch.set_facecolor("#f4f4f4")
    fig.text(0.02, 0.5, txt, family="monospace", fontsize=12, va="center")
    fig.savefig(OUT / f"{nome}.png", dpi=150, facecolor=fig.get_facecolor()); plt.close(fig)
