"""Foguetinho (crash) em 1 milhão de jogadores: margem da casa, Martingale e o lado do dono.

Roda tudo: python foguetinho.py   (~1-2 min, gráficos em ./site/graficos)
Fórmula do jogo: a mesma do analise_crash.ipynb (Roobet, provably fair).
"""
import hashlib, hmac
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SALT = "0xd2867566759e9158bda9bf93b343bbd9aa02ce1e0c5bc2b37a2d70d391b04f14"
ULTIMO_HASH = "5ec9caae6ebf166e0ea5220846eb1b1b83421e4b1a20dc561b17e84f111259fa"
OUT = Path(__file__).parent / "site" / "graficos"; OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(42)


# ---------- 1. o jogo ----------
def resultado(h_partida):                     # idêntico ao notebook de 2024
    h = hmac.new(h_partida.encode(), SALT.encode(), hashlib.sha256).hexdigest()
    if int(h, 16) % 33 == 0:
        return 1.0
    h, e = int(h[:13], 16), 2**52
    return ((100 * e - h) // (e - h)) / 100.0


def historico_real(n=500_000):
    h, out = ULTIMO_HASH, np.empty(n)
    for i in range(n):
        out[i] = resultado(h)
        h = hashlib.sha256(h.encode()).hexdigest()
    return out


def p_chegar(x):
    """P(foguete chega em x). 1/33 explode em 1.00x; o resto: floor(1 + 99/(1-u))/100."""
    return 32 / 33 * 99 / (100 * np.asarray(x) - 1)


def sortear(shape, justo=False):
    u = rng.random(shape)
    if justo:                                 # jogo sem margem: P(chegar em x) = 1/x
        return 1 / (1 - u)
    r = np.floor(1 + 99 / (1 - u)) / 100
    return np.where(rng.random(shape) < 1 / 33, 1.0, r)


# ---------- 2. o jogador ----------
def martingale_2024(res, alvo=2, base=0.01, corrigido=False):
    """O loop do notebook. corrigido=False reproduz o bug: `if alvo >= i` = ganha quando o foguete CAI antes do alvo."""
    saldo, erro, maior = 0.0, 0, 0.0
    for r in res:
        aposta = base * 2**erro
        maior = max(maior, aposta)
        ganhou = (r >= alvo) if corrigido else (alvo >= r)
        if ganhou:
            saldo += aposta * (alvo - 1); erro = 0
        else:
            saldo -= aposta; erro += 1
    return saldo, maior


def jogadores(n, rodadas, banca, base, alvo, martingale=True):
    """n jogadores independentes. Para quem não cobre a próxima aposta (quebrou) ou ao fim das rodadas."""
    p = float(p_chegar(alvo))
    saldo, aposta = np.full(n, banca), np.full(n, base)
    volume, ativo = np.zeros(n), np.ones(n, bool)
    for _ in range(rodadas):
        ativo &= aposta <= saldo + 1e-9
        ganhou = rng.random(n) < p
        a = np.where(ativo, aposta, 0.0)
        volume += a
        saldo += np.where(ganhou, a * (alvo - 1), -a)
        if martingale:
            aposta = np.where(ganhou, base, aposta * 2)
    return saldo - banca, volume, ~ativo


# ---------- 3. a casa ----------
def plateia(teto=None, n=1000):
    """Uma rodada típica: n apostadores (aposta lognormal, mediana R$10) + 1 baleia de R$1.000 em 500x.
    teto = lucro máximo por aposta: quem pede mais tem a aposta cortada para aposta*(alvo-1) <= teto."""
    g = np.random.default_rng(7)              # mesma plateia em todo cenário
    aposta = g.lognormal(np.log(10), 1.0, n)
    faixa = g.choice([(1.1, 2), (2, 10), (10, 100), (100, 1000)], n, p=[.5, .35, .14, .01])
    alvo = np.round(np.exp(g.uniform(np.log(faixa[:, 0]), np.log(faixa[:, 1]))), 2)
    aposta, alvo = np.append(aposta, 1000), np.append(alvo, 500)
    if teto is not None:
        aposta = np.minimum(aposta, teto / (alvo - 1))
    o = np.argsort(alvo)
    # ponytail: mesma plateia em toda rodada; sortear plateias se variância de aposta importar
    return alvo[o], np.concatenate([[0], np.cumsum((aposta * alvo)[o])]), aposta.sum()


def casa(banca, rodadas, caminhos, teto=None, justo=False, guardar=20):
    """Resultado de `caminhos` casas independentes, todas com a mesma plateia."""
    alvos, pago_acum, volume = plateia(teto)
    acum, quebrou = np.zeros(caminhos), np.zeros(caminhos, bool)
    curvas, bloco = [], 2000
    for _ in range(rodadas // bloco):
        r = sortear((caminhos, bloco), justo)
        pago = pago_acum[np.searchsorted(alvos, r, side="right")]   # paga quem pediu saque <= r
        pnl = volume - pago   # ponytail: teto fixo em R$; sites reais usam % da banca atual (Kelly)
        c = acum[:, None] + np.cumsum(pnl, axis=1)
        quebrou |= c.min(axis=1) < -banca
        acum = c[:, -1]
        curvas.append(c[:guardar, ::50])
    return acum, quebrou, np.hstack(curvas), volume


# ---------- relatório ----------
def brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


if __name__ == "__main__":
    # 1. margem
    assert resultado("bfb99dd5642e6e21733cccb66272e603117760e0d9cffa1eb3a5c19a0520e46f") == 3.08  # referência do notebook
    res = historico_real()
    print("== 1. MARGEM (500 mil rodadas reais) ==")
    for x in (1.01, 1.5, 2, 3, 5, 10, 100, 1000):
        real, teo = (res >= x).mean(), p_chegar(x)
        print(f"alvo {x:>7}x  chega {real:7.3%} (fórmula {teo:7.3%})  EV real {x*real-1:+.2%}  EV fórmula {x*teo-1:+.2%}")
    print(f"explodiu em 1.00x: {(res == 1).mean():.3%} (1/33 + 32/33 * 1/100 = {1/33 + 32/33/100:.3%})")
    xs = np.linspace(1.01, 50, 400)
    plt.figure(figsize=(8, 4))
    plt.plot(xs, [x * (res >= x).mean() - 1 for x in xs], lw=1, label="500 mil rodadas reais")
    plt.plot(xs, xs * p_chegar(xs) - 1, lw=2, label="fórmula")
    plt.axhline(0, c="k", lw=.5); plt.ylim(-.15, .1)
    plt.xlabel("saque em (x)"); plt.ylabel("retorno por R$1 apostado"); plt.legend(); plt.title("Não existe alvo que dê lucro")
    plt.tight_layout(); plt.savefig(OUT / "1_margem.png", dpi=130); plt.close()

    # errata
    print("\n== ERRATA do artigo de 2024 (Martingale 2x, base 0,01, 500 mil rodadas) ==")
    print("código antigo (alvo >= i):", martingale_2024(res))
    s, m = martingale_2024(res, corrigido=True)
    print(f"corrigido (i >= alvo):     saldo {s:.2f}  maior aposta {m:.2f}  (sem limite de banca)")
    perdas = np.diff(np.flatnonzero(np.r_[True, res >= 2, True])) - 1
    print(f"maior sequência abaixo de 2x: {perdas.max()}")
    saldo, aposta = 1000.0, 0.01
    for i, r in enumerate(res):
        if aposta > saldo:
            print(f"banca de R$1000: quebra na rodada {i:,} ({i*12/3600:.0f} h a 12 s/rodada), saldo {saldo:.2f}, precisava apostar {aposta:.2f}")
            break
        saldo += aposta if r >= 2 else -aposta
        aposta = 0.01 if r >= 2 else aposta * 2

    # 2. 1 milhão de jogadores
    N, RODADAS, BANCA, BASE = 1_000_000, 500, 100.0, 0.10
    print(f"\n== 2. {N:,} JOGADORES, {RODADAS} rodadas, banca {brl(BANCA)}, aposta inicial {brl(BASE)}, alvo 2x ==")
    for nome, mg in (("Martingale", True), ("Aposta fixa", False)):
        lucro, vol, quebrou = jogadores(N, RODADAS, BANCA, BASE, 2.0, mg)
        print(f"-- {nome}")
        print(f"   no lucro {(lucro > 0).mean():.1%} | quebraram {quebrou.mean():.1%} | mediana {brl(np.median(lucro))} | média {brl(lucro.mean())}")
        print(f"   volume apostado {brl(vol.sum())} | casa ganhou {brl(-lucro.sum())} = {-lucro.sum()/vol.sum():.2%} do volume (teoria {1-2*p_chegar(2):.2%})")
        if mg:
            plt.figure(figsize=(8, 4))
            plt.hist(lucro, bins=200, log=True)
            plt.xlabel("resultado do jogador (R$)"); plt.ylabel("jogadores (log)")
            plt.title(f"Martingale: {(lucro > 0).mean():.0%} ganham um pouco, {quebrou.mean():.0%} quebram (perdem R$ 50 a R$ 100)")
            plt.tight_layout(); plt.savefig(OUT / "2_jogadores.png", dpi=130); plt.close()
            assert abs(-lucro.sum() / vol.sum() - (1 - 2 * p_chegar(2))) < .003   # a soma tem que bater a margem

    # 3. o dono
    BANCA_CASA, RODADAS_C, CAM = 1_000_000, 100_000, 1000
    print(f"\n== 3. A CASA: banca {brl(BANCA_CASA)}, {RODADAS_C:,} rodadas (~2 semanas), {CAM} casas simuladas ==")
    fig, ax = plt.subplots(2, 2, figsize=(11, 7), sharex=True)
    for k, (nome, teto, justo) in enumerate((
            ("Sem margem, sem teto", None, True),
            ("Sem margem, teto 1% da banca", 10_000, True),
            ("Com margem, sem teto", None, False),
            ("Com margem, teto 1% da banca", 10_000, False))):
        acum, quebrou, curvas, _ = casa(BANCA_CASA, RODADAS_C, CAM, teto, justo)
        ok = acum[~quebrou]
        print(f"{nome:30} quebrou {quebrou.mean():6.1%} | terminou no prejuízo {(acum < 0).mean():6.1%} | lucro mediano das sobreviventes {brl(np.median(ok)) if ok.size else '-'}")
        a = ax.flat[k]
        a.plot(np.arange(curvas.shape[1]) * 50, curvas.T / 1e6, lw=.7)
        a.axhline(-BANCA_CASA / 1e6, c="r", ls="--", lw=1)
        a.set_title(f"{nome}\nquebrou {quebrou.mean():.0%}", fontsize=10); a.set_ylabel("lucro da casa (R$ milhões)")
    for a in ax[1]: a.set_xlabel("rodadas")
    plt.tight_layout(); plt.savefig(OUT / "3_casa.png", dpi=130); plt.close()

    # 4. dimensionando: teto x risco de ruína (com margem)
    print("\n== 4. QUANTO TETO A CASA AGUENTA (banca R$ 1 mi, 100 mil rodadas) ==")
    print("teto/aposta     volume/rodada   μ/rodada     σ/rodada   ruína fórmula  ruína simulada  banca p/ ruína 0,1%")
    for teto in (None, 100_000, 10_000, 1_000):
        alvos, pago_acum, vol = plateia(teto)
        pnl = vol - pago_acum[np.searchsorted(alvos, sortear(2_000_000), side="right")]
        mu, sd = pnl.mean(), pnl.std()            # 2 mi de rodadas: erro de μ ~2%
        quebrou = casa(BANCA_CASA, RODADAS_C, CAM, teto)[1].mean()
        print(f"{str(teto):>10} {brl(vol):>16} {brl(mu):>12} {brl(sd):>14} {np.exp(-2*mu*BANCA_CASA/sd**2):>10.1%} {quebrou:>12.1%} {brl(np.log(1000)*sd**2/(2*mu)):>20}")
