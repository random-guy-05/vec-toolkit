# La validazione locale può invertire la classifica ufficiale

**Italiano · Reliability Lab 14 · Esercizio di affidabilità con soluzione**

Un sostituto locale aiuta nella selezione solo se il suo ordinamento si trasferisce. Punteggi locali alti non lo dimostrano; i valori uguali richiedono ranghi a pari merito.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 14 --seed 7
```

## Domanda

Che cosa significa Spearman pari a -1?

## Risultato di riferimento: seme 7

```json
{
  "local_scores": [
    1.0,
    2.0,
    2.0,
    4.0
  ],
  "official_scores": [
    4.0,
    2.0,
    2.0,
    1.0
  ],
  "tie_aware_spearman": -1.0,
  "constant_series_correlation": null
}
```

## Interpretazione

Le classifiche sono esattamente inverse, compreso il pareggio centrale. Una serie costante dà correlazione indefinita: null.

## Provate un altro caso

Rompete un pareggio cambiando un punteggio e ricalcolate i ranghi.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/14-proxy-rank-reversal.md) · [Sources and scope](../../SOURCES.md)
