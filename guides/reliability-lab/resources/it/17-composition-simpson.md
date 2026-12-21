# Ogni tipo può aumentare mentre la media complessiva cala

**Italiano · Reliability Lab 17 · Esercizio di affidabilità con soluzione**

La media aggregata dipende da espressione per tipo e composizione. Una miscela spostata verso tipi poco espressi può invertire la direzione complessiva.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 17 --seed 7
```

## Domanda

Perché la media scende se entrambi i tipi aumentano?

## Risultato di riferimento: seme 7

```json
{
  "type_means_before": [
    1.0,
    8.0
  ],
  "type_means_after": [
    2.0,
    9.0
  ],
  "aggregate_before": 7.3,
  "aggregate_after": 2.7
}
```

## Interpretazione

La composizione favorisce cellule a bassa espressione. Il suo effetto supera gli aumenti interni.

## Provate un altro caso

Mantenete fisse le proporzioni e ripetete il calcolo.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/17-composition-simpson.md) · [Sources and scope](../../SOURCES.md)
