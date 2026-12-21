# Struttura tra geni e struttura spaziale sono diverse

**Italiano · Reliability Lab 20 · Esercizio di affidabilità con soluzione**

Permutare righe intere conserva alcuni riassunti tra geni. Con posizioni fisse cambia quali stati sono vicini: preservare una struttura non prova l'altra.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 20 --seed 7
```

## Domanda

Quale riassunto è invariante alla permutazione?

## Risultato di riferimento: seme 7

```json
{
  "gene_pair_functional_before": 0.9446099464524159,
  "gene_pair_functional_after": 0.9446099464524159,
  "sequence_neighbor_distance_before": 2.1422813806369296,
  "sequence_neighbor_distance_after": 2.1619532929742107,
  "lesson": "Gene-gene structure and spatial structure answer different questions."
}
```

## Interpretazione

La media delle differenze tra geni viene solo riordinata. Le distanze tra righe consecutive cambiano generalmente; qui rappresentano vicini su una linea fissa.

## Provate un altro caso

Permutate insieme posizioni ed espressioni e spiegate la relazione preservata.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/20-gene-versus-spatial-structure.md) · [Sources and scope](../../SOURCES.md)
