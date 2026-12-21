# Um número fixo de vizinhos muda de escala física

**Português brasileiro · Reliability Lab 08 · Exercício de confiabilidade com resolução**

Os k vizinhos mais próximos fixam uma quantidade de células, não um raio físico. Amostras mais densas aproximam os vizinhos no mesmo domínio.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 08 --seed 7
```

## Pergunta

O que acontece com a extensão de 15 vizinhos?

## Resultado de referência: semente 7

```json
{
  "domain_length": 1,
  "fixed_neighbor_count": 15,
  "physical_span": {
    "100": 0.15151515151515152,
    "1000": 0.015015015015015015,
    "10000": 0.0015001500150015
  }
}
```

## Interpretação

A distância da extremidade à posição 15 diminui quando o segmento unitário recebe mais pontos.

## Experimente outra situação

Fixe um raio e conte quantos pontos ele contém em cada densidade.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/08-fixed-knn-scale.md) · [Sources and scope](../../SOURCES.md)
