# Un changement partagé entre types n'est pas forcément technique

**Français · Reliability Lab 13 · Exercice de fiabilité commenté**

La médiane des changements entre types sépare un composant commun et des résidus spécifiques. Attribuer le premier à un effet technique exige une hypothèse : une réponse biologique large peut également être commune.

## Exécuter l'exemple

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

## Question

Quelle quantité est identifiée, et quelle cause ne l'est pas ?

## Résultat de référence : graine 7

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

## Interprétation

La construction retrouve son composant commun. Les mêmes nombres pourraient représenter une réponse biologique ; le calcul n'en identifie pas la cause.

## Aller plus loin

Ajoutez le même effet biologique à tous les types et répétez la décomposition.

## Limites

Cet exemple isole un mécanisme numérique. Il ne mesure pas son importance dans des données réelles, ne prouve pas une interprétation causale et ne remplace pas l'évaluateur officiel. Conservez les hypothèses, la provenance et les données originales.

Édition adaptée avec assistance automatique, sans validation certifiée par une personne de langue maternelle française. Les corrections sont bienvenues. L'anglais reste la référence factuelle ; le code et les valeurs mathématiques sont conservés.

[Source code](../../tools/experiments.py) · [Canonical English](../en/13-common-shift-confounding.md) · [Sources and scope](../../SOURCES.md)
