# O viés de limitar deslocamentos aditivos a zero

**Português brasileiro · Reliability Lab 03 · Exercício de confiabilidade com resolução**

Somar uma constante e recortar valores negativos é uma transformação não linear. Zeros não podem diminuir, portanto a mudança da média não é a constante pretendida.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Pergunta

A média diminui exatamente 0.5?

## Resultado de referência: semente 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Interpretação

Não. O recorte remove parte da diminuição e a média final fica acima do alvo aritmético.

## Experimente outra situação

Varie a fração de zeros e compare as médias.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
