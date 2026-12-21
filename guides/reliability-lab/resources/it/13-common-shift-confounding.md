# Un cambiamento comune non è necessariamente tecnico

**Italiano · Reliability Lab 13 · Esercizio di affidabilità con soluzione**

La mediana tra tipi separa una componente comune e residui specifici. Chiamare tecnica quella componente richiede un'ipotesi: anche una risposta biologica generale può essere comune.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

## Domanda

Il calcolo identifica la causa?

## Risultato di riferimento: seme 7

```json
{
  "observed_type_deltas": [
    [
      -1.0,
      1.5
    ],
    [
      -1.0,
      -0.5
    ],
    [
      -1.0,
      0.5
    ]
  ],
  "common_component": [
    -1.0,
    0.5
  ],
  "residual": [
    [
      0.0,
      1.0
    ],
    [
      0.0,
      -1.0
    ],
    [
      0.0,
      0.0
    ]
  ],
  "caveat": "Common biology and batch remain confounded without additional assumptions."
}
```

## Interpretazione

No. Recupera la componente costruita, ma gli stessi numeri possono rappresentare una risposta biologica condivisa.

## Provate un altro caso

Aggiungete lo stesso effetto biologico a tutti i tipi.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/13-common-shift-confounding.md) · [Sources and scope](../../SOURCES.md)
