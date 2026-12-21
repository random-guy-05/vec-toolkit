# Autovalori vicini rendono instabili gli assi PCA

**Italiano · Reliability Lab 09 · Esercizio di affidabilità con soluzione**

Con autovalori ripetuti, gli assi individuali non sono unici nel sottospazio. Una perturbazione minuscola può ruotare molto un asse senza cambiare sensibilmente la covarianza.

## Eseguire l'esempio

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

## Domanda

Come può comparire una rotazione di circa 45 gradi?

## Risultato di riferimento: seme 7

```json
{
  "covariance_perturbation": 1.4142135623730952e-08,
  "principal_axis_angle_degrees": 45.00000000000001,
  "eigenvalues": [
    0.1,
    1.0,
    1.0
  ]
}
```

## Interpretazione

I due autovalori principali sono uguali. La perturbazione seleziona un'altra base valida nello stesso piano.

## Provate un altro caso

Portate un autovalore principale a 1.2 e confrontate l'angolo.

## Limiti

L'esempio isola un meccanismo numerico. Non ne dimostra l'importanza nei dati reali, non identifica cause e non sostituisce il valutatore ufficiale. Conservate ipotesi, provenienza e dati originali.

Edizione adattata con assistenza automatica, senza revisione certificata di un madrelingua. Sono benvenute correzioni. L'inglese è il riferimento fattuale; codice e valori matematici restano invariati.

[Source code](../../tools/experiments.py) · [Canonical English](../en/09-pca-eigenvalue-gap.md) · [Sources and scope](../../SOURCES.md)
