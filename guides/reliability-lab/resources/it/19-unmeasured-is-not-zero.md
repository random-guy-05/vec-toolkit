# Un gene non misurato non è uno zero misurato

**Italiano · Reliability Lab 19 · Esercizio di affidabilità con soluzione**

Riempire con zero un gene assente nasconde se è stato misurato. Una maschera di misurazione mantiene la distinzione prima dell'imputazione.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## Domanda

Quale informazione si perde?

## Risultato di riferimento: seme 7

```json
{
  "measured_zero": {
    "gene": "G",
    "measured": true,
    "value": 0
  },
  "absent_panel_gene": {
    "gene": "G",
    "measured": false,
    "value": null
  },
  "zero_fill_cannot_preserve_measurement_status": true
}
```

## Interpretazione

Si perde lo stato di misurazione. L'esempio conserva measured e usa null per il valore non misurato.

## Provate un altro caso

Aggiungete un dato mancante per errore di elaborazione e distinguete i tre casi.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
