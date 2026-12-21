# Una stima non distorta di MMD può essere negativa

**Italiano · Reliability Lab 07 · Esercizio di affidabilità con soluzione**

La distanza quadratica di popolazione è non negativa. Lo stimatore non distorto rimuove termini diagonali e può essere negativo con campioni piccoli; quello distorto li conserva.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## Domanda

Perché gli stimatori hanno segni diversi?

## Risultato di riferimento: seme 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## Interpretazione

La correzione diagonale modifica la stima finita. Una stima negativa non rende negativa la distanza di popolazione.

## Provate un altro caso

Allontanate il secondo campione mantenendo fisso il kernel.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
