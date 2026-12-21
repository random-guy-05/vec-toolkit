# Une séparation de cellules peut partager tous les spécimens

**Français · Reliability Lab 15 · Exercice de fiabilité commenté**

Un tirage aléatoire de cellules peut placer des cellules du même embryon dans l'apprentissage et le test. Les effets du spécimen restent partagés malgré des lignes distinctes.

## Exécuter l'exemple

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

## Question

Combien d'identifiants de spécimen sont communs aux deux côtés ?

## Résultat de référence : graine 7

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

## Interprétation

La séparation cellulaire partage des spécimens. La séparation explicite par groupe n'en partage aucun. Un grand effectif cellulaire ne crée pas autant d'embryons indépendants.

## Aller plus loin

Donnez deux alias au même embryon et expliquez la fuite qu'une comparaison littérale manquerait.

## Limites

Cet exemple isole un mécanisme numérique. Il ne mesure pas son importance dans des données réelles, ne prouve pas une interprétation causale et ne remplace pas l'évaluateur officiel. Conservez les hypothèses, la provenance et les données originales.

Édition adaptée avec assistance automatique, sans validation certifiée par une personne de langue maternelle française. Les corrections sont bienvenues. L'anglais reste la référence factuelle ; le code et les valeurs mathématiques sont conservés.

[Source code](../../tools/experiments.py) · [Canonical English](../en/15-specimen-holdout.md) · [Sources and scope](../../SOURCES.md)
