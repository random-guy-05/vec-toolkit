# Ativar zeros empatados com apoio espacial

**Português brasileiro · Reliability Lab 04 · Exercício de confiabilidade com resolução**

Um transporte de quantis precisa decidir quais zeros ativar. Escolha aleatória e apoio de vizinhos geram distribuições espaciais diferentes, mesmo com o mesmo número de ativações.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 04 --seed 7
```

## Pergunta

Quais células o apoio local seleciona?

## Resultado de referência: semente 7

```json
{
  "zero_cells": [
    0,
    1,
    2,
    3
  ],
  "random_activation": [
    2,
    3
  ],
  "supported_activation": [
    1,
    0
  ],
  "support": [
    0.9,
    0.8,
    0.2,
    0.1,
    2.0
  ]
}
```

## Interpretação

Os zeros com apoio 0.9 e 0.8. Um sorteio pode coincidir; um único sorteio não prova superioridade geral.

## Experimente outra situação

Inverta o apoio mantendo fixa a quantidade ativada.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/04-zero-tie-activation.md) · [Sources and scope](../../SOURCES.md)
