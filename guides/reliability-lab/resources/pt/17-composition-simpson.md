# Todos os tipos podem aumentar enquanto a média cai

**Português brasileiro · Reliability Lab 17 · Exercício de confiabilidade com resolução**

A média agregada depende de expressão por tipo e composição. Uma mistura que passa a favorecer tipos pouco expressos pode inverter a direção global.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 17 --seed 7
```

## Pergunta

Por que a média cai se ambos os tipos aumentam?

## Resultado de referência: semente 7

```json
{
  "type_means_before": [
    1.0,
    8.0
  ],
  "type_means_after": [
    2.0,
    9.0
  ],
  "aggregate_before": 7.3,
  "aggregate_after": 2.7
}
```

## Interpretação

A composição se desloca para células de baixa expressão. Esse efeito domina os aumentos internos.

## Experimente outra situação

Mantenha as proporções constantes e repita o cálculo.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/17-composition-simpson.md) · [Sources and scope](../../SOURCES.md)
