# Le biais créé par l'écrêtage d'un décalage additif

**Français · Reliability Lab 03 · Exercice de fiabilité commenté**

Décaler toutes les valeurs puis les borner à zéro ne décale pas exactement la moyenne. Les zéros ne peuvent pas diminuer ; l'écrêtage rend la transformation non linéaire.

## Exécuter l'exemple

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Question

La moyenne diminue-t-elle exactement de 0.5 ?

## Résultat de référence : graine 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Interprétation

Non. Une partie de la diminution prévue disparaît au seuil zéro. La moyenne obtenue dépasse la moyenne visée.

## Aller plus loin

Modifiez la proportion de zéros et mesurez l'écart entre moyenne visée et moyenne obtenue.

## Limites

Cet exemple isole un mécanisme numérique. Il ne mesure pas son importance dans des données réelles, ne prouve pas une interprétation causale et ne remplace pas l'évaluateur officiel. Conservez les hypothèses, la provenance et les données originales.

Édition adaptée avec assistance automatique, sans validation certifiée par une personne de langue maternelle française. Les corrections sont bienvenues. L'anglais reste la référence factuelle ; le code et les valeurs mathématiques sont conservés.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
