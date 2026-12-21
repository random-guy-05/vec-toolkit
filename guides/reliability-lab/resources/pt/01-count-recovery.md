# Quando a expressão normalizada não recupera moléculas

**Português brasileiro · Reliability Lab 01 · Exercício de confiabilidade com resolução**

CP10K remove o total da linha. Se as contagens positivas compartilham um fator inteiro, o menor valor positivo não identifica necessariamente uma molécula.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 01 --seed 7
```

## Pergunta

Por que a primeira linha não é recuperada?

## Resultado de referência: semente 7

```json
{
  "input_counts": [
    [
      2.0,
      4.0,
      8.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "recovered_counts": [
    [
      1.0,
      2.0,
      4.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "exact_rows": 1,
  "lesson": "Normalization loses a common integer factor."
}
```

## Interpretação

[2,4,8] e [1,2,4] têm as mesmas proporções. A normalização perde o fator comum; [1,3,5] contém uma observação de uma molécula.

## Experimente outra situação

Compare [3,6,12] com [1,6,12].

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/01-count-recovery.md) · [Sources and scope](../../SOURCES.md)
