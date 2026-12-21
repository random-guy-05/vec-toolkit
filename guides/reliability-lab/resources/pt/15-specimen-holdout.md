# Separar células pode compartilhar todos os espécimes

**Português brasileiro · Reliability Lab 15 · Exercício de confiabilidade com resolução**

Uma divisão aleatória pode colocar células do mesmo embrião em treino e teste. As linhas diferem, mas os efeitos compartilhados do espécime permanecem.

## Executar

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

## Pergunta

Quantos espécimes aparecem dos dois lados?

## Resultado de referência: semente 7

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

## Interpretação

A divisão por células compartilha espécimes. A divisão explícita por grupos não compartilha nenhum; células não equivalem a embriões independentes.

## Experimente outra situação

Atribua dois nomes ao mesmo embrião e discuta a fuga não detectada.

## Limitações

O exemplo isola um mecanismo numérico. Não comprova sua importância em dados reais, não identifica causas e não substitui o avaliador oficial. Preserve hipóteses, procedência e dados originais.

Edição adaptada com assistência automática, sem revisão certificada de falante nativo. Correções são bem-vindas. O inglês é a referência factual; código e valores matemáticos são preservados.

[Source code](../../tools/experiments.py) · [Canonical English](../en/15-specimen-holdout.md) · [Sources and scope](../../SOURCES.md)
