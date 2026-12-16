# Análise Foguetinho

Parte 2 de [Análise sobre "estratégia" de apostas](https://medium.com/@douglasmasouza7/an%C3%A1lise-sobre-estrat%C3%A9gia-de-apostas-68f6a0fd14e0) ([repo da parte 1](https://github.com/Douglas-At/AnaliseRoleta)).

Artigo: [Coloquei 1 milhão de jogadores no foguetinho: 70% ganharam, e a casa lucrou mesmo assim](https://medium.com/@douglasmasouza7/coloquei-1-milh%C3%A3o-de-jogadores-no-foguetinho-70-ganharam-e-a-casa-lucrou-mesmo-assim-02132b0cc0a5).

Simulador online: **https://foguetinho.163.176.216.227.sslip.io**. Jogue o crash como apostador (Martingale, D'Alembert ou aposta fixa) ou como dono da casa, e tente não quebrar.

## O que tem aqui

| Arquivo | O que é |
|---|---|
| `foguetinho.py` | O estudo inteiro: margem da casa (500 mil rodadas reais), 1 milhão de jogadores no Martingale e o risco de ruína da casa |
| `resultado.txt` | Saída do script |
| `site/index.html` | Simulador (HTML + JS, sem dependências) |
| `site/estudo.html` | Estudo com hipóteses, testes e conclusões |

```bash
pip install numpy matplotlib
python foguetinho.py      # ~2 min, gráficos em site/graficos
```

## Conclusões em 3 linhas

- A margem da casa no crash é de 3% a 4%: uma rodada em cada 33 explode em 1.00x, e o resultado é sempre arredondado para baixo.
- 1 milhão de jogadores no Martingale: 70% saem no lucro, e mesmo assim a casa leva 3,52% de tudo o que foi apostado.
- A casa também quebra sem teto de lucro por aposta (36% das casas simuladas). O risco segue `e^(-2μB/σ²)`.

## Deploy

Arquivos estáticos servidos pelo Caddy na VPS a partir de um clone deste repositório. Para atualizar: `ssh oci 'cd /var/www/foguetinho && git pull'`.

---

Desenvolvido com auxílio de inteligência artificial (Claude).
