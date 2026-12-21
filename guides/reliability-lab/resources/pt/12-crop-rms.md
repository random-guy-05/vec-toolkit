# Recortar reduz RMS sem crescimento biológico

**Português brasileiro · Reliability Lab 12 · Exercício de confiabilidade com resolução**

O raio RMS descreve a nuvem observada em relação ao próprio centro. Um recorte central remove pontos distantes sem mover as células mantidas.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

## Pergunta

Por que o raio recortado diminui?

## Resultado de referência: semente 7

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

## Interpretação

São excluídos pontos a distância maior que 1.5. Nenhum desenvolvimento foi simulado; a mudança é observacional.

## Experimente outra situação

Recorte apenas um lado e recalcule centro e raio.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/12-crop-rms.md) · [Sources and scope](../../SOURCES.md)
