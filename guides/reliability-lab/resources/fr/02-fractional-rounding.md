# Arrondir des comptes fractionnaires sans perte systématique

**Français · Reliability Lab 02 · Exercice de fiabilité commenté**

La troncature réduit systématiquement la moyenne des comptes fractionnaires. Un arrondi aléatoire ajoute un tirage de Bernoulli pour la partie fractionnaire : il préserve l'espérance, mais chaque réalisation reste variable.

## Exécuter l'exemple

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 02 --seed 7
```

## Question

Quelle opération conserve les valeurs en moyenne ?

## Résultat de référence : graine 7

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

## Interprétation

La troncature donne 0,0,1,3. La moyenne de nombreux arrondis aléatoires approche 0.2,0.7,1.4,3.8. Le programme vérifie l'erreur empirique.

## Aller plus loin

Réduisez les répétitions de 100000 à 100 et comparez plusieurs graines.

## Limites

Cet exemple isole un mécanisme numérique. Il ne mesure pas son importance dans des données réelles, ne prouve pas une interprétation causale et ne remplace pas l'évaluateur officiel. Conservez les hypothèses, la provenance et les données originales.

Édition adaptée avec assistance automatique, sans validation certifiée par une personne de langue maternelle française. Les corrections sont bienvenues. L'anglais reste la référence factuelle ; le code et les valeurs mathématiques sont conservés.

[Source code](../../tools/experiments.py) · [Canonical English](../en/02-fractional-rounding.md) · [Sources and scope](../../SOURCES.md)
