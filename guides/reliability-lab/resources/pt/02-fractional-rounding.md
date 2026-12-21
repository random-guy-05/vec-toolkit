# Arredondamento aleatório de contagens fracionárias

**Português brasileiro · Reliability Lab 02 · Exercício de confiabilidade com resolução**

Truncar reduz a média sistematicamente. Acrescentar uma variável de Bernoulli para a parte fracionária preserva a esperança, mas introduz variabilidade em cada realização.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 02 --seed 7
```

## Pergunta

Qual operação preserva os valores em média?

## Resultado de referência: semente 7

```json
{
  "target": [
    0.2,
    0.7,
    1.4,
    3.8
  ],
  "floor": [
    0.0,
    0.0,
    1.0,
    3.0
  ],
  "randomized_mean": [
    0.202,
    0.70021,
    1.39812,
    3.79941
  ],
  "max_error": 0.0020000000000000018
}
```

## Interpretação

O piso produz 0,0,1,3. A média de muitos arredondamentos aleatórios aproxima 0.2,0.7,1.4,3.8.

## Experimente outra situação

Reduza as repetições de 100000 para 100 e varie a semente.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/02-fractional-rounding.md) · [Sources and scope](../../SOURCES.md)
