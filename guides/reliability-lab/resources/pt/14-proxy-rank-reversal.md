# Uma validação local pode inverter a classificação oficial

**Português brasileiro · Reliability Lab 14 · Exercício de confiabilidade com resolução**

Uma avaliação substituta só ajuda a escolher modelos se sua ordenação se transferir. Pontuações locais altas não demonstram isso, e empates exigem tratamento adequado.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 14 --seed 7
```

## Pergunta

O que significa Spearman igual a -1?

## Resultado de referência: semente 7

```json
{
  "local_scores": [
    1.0,
    2.0,
    2.0,
    4.0
  ],
  "official_scores": [
    4.0,
    2.0,
    2.0,
    1.0
  ],
  "tie_aware_spearman": -1.0,
  "constant_series_correlation": null
}
```

## Interpretação

As ordens se invertem exatamente, incluindo o empate central. Para uma série constante a correlação é indefinida: null.

## Experimente outra situação

Desfaça um empate alterando uma pontuação e recalcule os postos.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/14-proxy-rank-reversal.md) · [Sources and scope](../../SOURCES.md)
