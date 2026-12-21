# Uma estimativa não viesada de MMD pode ser negativa

**Português brasileiro · Reliability Lab 07 · Exercício de confiabilidade com resolução**

A distância populacional é não negativa, mas o estimador não viesado remove termos diagonais e pode ser negativo com poucas observações. O estimador viesado mantém esses termos.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## Pergunta

Por que os sinais diferem?

## Resultado de referência: semente 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## Interpretação

A correção diagonal modifica a estimativa finita. Uma estimativa negativa não implica distância populacional negativa.

## Experimente outra situação

Afaste a segunda amostra mantendo o núcleo fixo.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
