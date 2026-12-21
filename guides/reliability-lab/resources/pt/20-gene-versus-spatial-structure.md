# Estrutura entre genes e estrutura espacial são diferentes

**Português brasileiro · Reliability Lab 20 · Exercício de confiabilidade com resolução**

Permutar linhas inteiras conserva alguns resumos entre genes. Com posições fixas, muda quais estados são vizinhos. Preservar uma estrutura não demonstra preservar a outra.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 20 --seed 7
```

## Pergunta

Qual resumo é invariante à permutação?

## Resultado de referência: semente 7

```json
{
  "gene_pair_functional_before": 0.9446099464524159,
  "gene_pair_functional_after": 0.9446099464524159,
  "sequence_neighbor_distance_before": 2.1422813806369296,
  "sequence_neighbor_distance_after": 2.1619532929742107,
  "lesson": "Gene-gene structure and spatial structure answer different questions."
}
```

## Interpretação

A média das diferenças entre genes só é reordenada. Distâncias entre linhas consecutivas geralmente mudam; aqui representam uma vizinhança linear fixa.

## Experimente outra situação

Permute posições e expressões juntas e explique a relação preservada.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/20-gene-versus-spatial-structure.md) · [Sources and scope](../../SOURCES.md)
