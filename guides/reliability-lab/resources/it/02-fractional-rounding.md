# Arrotondamento stocastico dei conteggi frazionari

**Italiano · Reliability Lab 02 · Esercizio di affidabilità con soluzione**

La troncatura abbassa sistematicamente la media. Un'estrazione di Bernoulli per la parte frazionaria mantiene il valore atteso, aggiungendo variabilità a ogni realizzazione.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 02 --seed 7
```

## Domanda

Quale operazione conserva i valori in media?

## Risultato di riferimento: seme 7

```json
{
  "target": [
    0.2,
    0.7,
    1.4,
    3.8
  ],
  "floor": [
    0.0,
    0.0,
    1.0,
    3.0
  ],
  "randomized_mean": [
    0.202,
    0.70021,
    1.39812,
    3.79941
  ],
  "max_error": 0.0020000000000000018
}
```

## Interpretazione

Il pavimento produce 0,0,1,3. Molti arrotondamenti casuali hanno medie vicine a 0.2,0.7,1.4,3.8.

## Provate un altro caso

Riducete le ripetizioni da 100000 a 100 e cambiate seme.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/02-fractional-rounding.md) · [Sources and scope](../../SOURCES.md)
