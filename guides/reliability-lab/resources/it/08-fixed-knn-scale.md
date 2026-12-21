# Un numero fisso di vicini cambia scala fisica

**Italiano · Reliability Lab 08 · Esercizio di affidabilità con soluzione**

I k vicini fissano un numero di cellule, non un raggio. Aumentando la densità sullo stesso dominio, la distanza fisica dei vicini diminuisce.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 08 --seed 7
```

## Domanda

Come cambia l'estensione di 15 vicini?

## Risultato di riferimento: seme 7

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

## Interpretazione

Sul segmento unitario, la distanza dall'estremo alla quindicesima posizione diminuisce con l'aumentare dei punti.

## Provate un altro caso

Fissate un raggio e contate i punti inclusi a ogni densità.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/08-fixed-knn-scale.md) · [Sources and scope](../../SOURCES.md)
