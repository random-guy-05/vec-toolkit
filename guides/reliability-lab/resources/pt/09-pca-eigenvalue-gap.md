# Autovalores próximos desestabilizam direções PCA

**Português brasileiro · Reliability Lab 09 · Exercício de confiabilidade com resolução**

Autovalores repetidos não definem eixos individuais únicos. Uma pequena perturbação pode girar um eixo muito mais do que altera a matriz de covariância.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

## Pergunta

Como surge uma rotação de cerca de 45 graus?

## Resultado de referência: semente 7

```json
{
  "covariance_perturbation": 1.4142135623730952e-08,
  "principal_axis_angle_degrees": 45.00000000000001,
  "eigenvalues": [
    0.1,
    1.0,
    1.0
  ]
}
```

## Interpretação

Os dois maiores autovalores são iguais. A perturbação escolhe outra base válida no mesmo plano.

## Experimente outra situação

Mude um autovalor principal para 1.2 e compare o ângulo.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/09-pca-eigenvalue-gap.md) · [Sources and scope](../../SOURCES.md)
