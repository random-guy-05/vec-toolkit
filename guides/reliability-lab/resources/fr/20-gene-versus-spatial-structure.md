# La structure entre gènes diffère de la structure spatiale

**Français · Reliability Lab 20 · Exercice de fiabilité commenté**

Permuter des lignes entières conserve certains résumés entre gènes. Si les positions restent fixes, cela change les états d'expression voisins. Une structure préservée ne démontre pas l'autre.

## Exécuter l'exemple

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 20 --seed 7
```

## Question

Quel résumé reste invariant à la permutation des lignes ?

## Résultat de référence : graine 7

```json
{
  "gene_pair_functional_before": 0.9446099464524159,
  "gene_pair_functional_after": 0.9446099464524159,
  "sequence_neighbor_distance_before": 2.1422813806369296,
  "sequence_neighbor_distance_after": 2.1619532929742107,
  "lesson": "Gene-gene structure and spatial structure answer different questions."
}
```

## Interprétation

La moyenne des différences entre gènes est seulement réordonnée. Les distances entre lignes consécutives changent généralement ; elles représentent ici un voisinage linéaire fixe.

## Aller plus loin

Permutez ensemble positions et expressions et expliquez la relation préservée.

## Limites

Cet exemple isole un mécanisme numérique. Il ne mesure pas son importance dans des données réelles, ne prouve pas une interprétation causale et ne remplace pas l'évaluateur officiel. Conservez les hypothèses, la provenance et les données originales.

Édition adaptée avec assistance automatique, sans validation certifiée par une personne de langue maternelle française. Les corrections sont bienvenues. L'anglais reste la référence factuelle ; le code et les valeurs mathématiques sont conservés.

[Source code](../../tools/experiments.py) · [Canonical English](../en/20-gene-versus-spatial-structure.md) · [Sources and scope](../../SOURCES.md)
