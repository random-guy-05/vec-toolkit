# Il bias introdotto dal taglio a zero

**Italiano · Reliability Lab 03 · Esercizio di affidabilità con soluzione**

Spostare tutti i valori e troncare quelli negativi non sposta esattamente la media. Gli zeri non possono diminuire, rendendo l'operazione non lineare.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Domanda

La media diminuisce esattamente di 0.5?

## Risultato di riferimento: seme 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Interpretazione

No. Il taglio elimina parte della diminuzione prevista e lascia una media superiore all'obiettivo.

## Provate un altro caso

Cambiate la frazione di zeri e misurate lo scarto.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
