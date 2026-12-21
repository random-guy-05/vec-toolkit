# Duas leis de crescimento produzem dois pontos médios

**Português brasileiro · Reliability Lab 11 · Exercício de confiabilidade com resolução**

Interpolar raio ou logaritmo do raio ajusta os mesmos extremos, mas dá tamanhos intermediários diferentes. Dois extremos não identificam a lei de crescimento.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 11 --seed 7
```

## Pergunta

Qual é o ponto médio entre 100 e 400?

## Resultado de referência: semente 7

```json
{
  "early_radius": 100.0,
  "late_radius": 400.0,
  "linear_midpoint": 250.0,
  "constant_log_growth_midpoint": 200.0
}
```

## Interpretação

A interpolação linear dá 250. Crescimento logarítmico constante dá a média geométrica 200. Cada resultado depende da hipótese.

## Experimente outra situação

Calcule as duas curvas em 0.25 e 0.75.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/11-growth-law.md) · [Sources and scope](../../SOURCES.md)
