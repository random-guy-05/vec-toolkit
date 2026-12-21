# Uma mudança comum não é necessariamente técnica

**Português brasileiro · Reliability Lab 13 · Exercício de confiabilidade com resolução**

A mediana entre tipos separa uma componente comum e resíduos. Chamar a componente comum de efeito técnico requer uma hipótese: biologia compartilhada pode produzir o mesmo padrão.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

## Pergunta

O cálculo identifica a causa?

## Resultado de referência: semente 7

```json
{
  "observed_type_deltas": [
    [
      -1.0,
      1.5
    ],
    [
      -1.0,
      -0.5
    ],
    [
      -1.0,
      0.5
    ]
  ],
  "common_component": [
    -1.0,
    0.5
  ],
  "residual": [
    [
      0.0,
      1.0
    ],
    [
      0.0,
      -1.0
    ],
    [
      0.0,
      0.0
    ]
  ],
  "caveat": "Common biology and batch remain confounded without additional assumptions."
}
```

## Interpretação

Não. Recupera a componente construída, mas os mesmos valores poderiam representar uma resposta biológica comum.

## Experimente outra situação

Adicione o mesmo efeito biológico a todos os tipos.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/13-common-shift-confounding.md) · [Sources and scope](../../SOURCES.md)
