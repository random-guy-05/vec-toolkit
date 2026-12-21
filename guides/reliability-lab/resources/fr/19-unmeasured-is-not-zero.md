# Un gène non mesuré n'est pas un zéro mesuré

**Français · Reliability Lab 19 · Exercice de fiabilité commenté**

Remplir d'un zéro un gène absent rend la matrice rectangulaire, mais cache si la mesure a eu lieu. Un masque de mesure préserve la distinction avant toute imputation.

## Exécuter l'exemple

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## Question

Quelle information le remplissage silencieux efface-t-il ?

## Résultat de référence : graine 7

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

## Interprétation

Il efface le statut de mesure. L'exemple conserve measured et utilise null pour la valeur non mesurée.

## Aller plus loin

Ajoutez une valeur manquante due à un échec de traitement et représentez les trois situations.

## Limites

Cet exemple isole un mécanisme numérique. Il ne mesure pas son importance dans des données réelles, ne prouve pas une interprétation causale et ne remplace pas l'évaluateur officiel. Conservez les hypothèses, la provenance et les données originales.

Édition adaptée avec assistance automatique, sans validation certifiée par une personne de langue maternelle française. Les corrections sont bienvenues. L'anglais reste la référence factuelle ; le code et les valeurs mathématiques sont conservés.

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
