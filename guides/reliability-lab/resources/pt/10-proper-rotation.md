# Alinhar por rotação exige restringir o determinante

**Português brasileiro · Reliability Lab 10 · Exercício de confiabilidade com resolução**

Um ajuste ortogonal livre pode usar reflexão. Rotações próprias exigem determinante +1 e preservam a orientação; a restrição muda as soluções possíveis.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 10 --seed 7
```

## Pergunta

Por que o ajuste perfeito tem determinante -1?

## Resultado de referência: semente 7

```json
{
  "unconstrained_determinant": -1.0000000000000007,
  "proper_determinant": 1.0000000000000016,
  "unconstrained_error": 6.891658975852732e-15,
  "proper_error": 15.367278961474724
}
```

## Interpretação

O alvo reflete um eixo. A reflexão o ajusta exatamente; a rotação própria deixa um erro residual.

## Experimente outra situação

Use uma rotação própria conhecida para gerar o alvo.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/10-proper-rotation.md) · [Sources and scope](../../SOURCES.md)
