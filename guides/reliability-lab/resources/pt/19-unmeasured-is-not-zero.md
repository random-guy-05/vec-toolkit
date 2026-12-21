# Gene não medido não é zero medido

**Português brasileiro · Reliability Lab 19 · Exercício de confiabilidade com resolução**

Preencher um gene ausente com zero oculta se houve medição. Uma máscara preserva essa distinção antes da imputação.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## Pergunta

Que informação o preenchimento silencioso perde?

## Resultado de referência: semente 7

```json
{
  "measured_zero": {
    "gene": "G",
    "measured": true,
    "value": 0
  },
  "absent_panel_gene": {
    "gene": "G",
    "measured": false,
    "value": null
  },
  "zero_fill_cannot_preserve_measurement_status": true
}
```

## Interpretação

Perde o estado de medição. O exemplo mantém measured e usa null para o valor não medido.

## Experimente outra situação

Acrescente ausência por falha de processamento e represente os três casos.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
