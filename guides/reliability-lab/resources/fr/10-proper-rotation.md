# L'alignement par rotation doit contraindre le déterminant

**Français · Reliability Lab 10 · Exercice de fiabilité commenté**

Un ajustement orthogonal libre peut utiliser une réflexion. Une rotation propre exige un déterminant +1 et conserve l'orientation. Cette contrainte change les solutions admissibles.

## Exécuter l'exemple

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 10 --seed 7
```

## Question

Pourquoi l'ajustement parfait a-t-il un déterminant -1 ?

## Résultat de référence : graine 7

```json
{
  "unconstrained_determinant": -1.0000000000000007,
  "proper_determinant": 1.0000000000000016,
  "unconstrained_error": 6.891658975852732e-15,
  "proper_error": 15.367278961474724
}
```

## Interprétation

La cible reflète un axe de la source. La réflexion l'ajuste exactement ; une rotation propre conserve le déterminant +1 et laisse une erreur.

## Aller plus loin

Construisez plutôt la cible avec une rotation propre connue et comparez les résidus.

## Limites

Cet exemple isole un mécanisme numérique. Il ne mesure pas son importance dans des données réelles, ne prouve pas une interprétation causale et ne remplace pas l'évaluateur officiel. Conservez les hypothèses, la provenance et les données originales.

Édition adaptée avec assistance automatique, sans validation certifiée par une personne de langue maternelle française. Les corrections sont bienvenues. L'anglais reste la référence factuelle ; le code et les valeurs mathématiques sont conservés.

[Source code](../../tools/experiments.py) · [Canonical English](../en/10-proper-rotation.md) · [Sources and scope](../../SOURCES.md)
