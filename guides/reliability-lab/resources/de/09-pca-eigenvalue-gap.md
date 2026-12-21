# Nahe Eigenwerte machen einzelne PCA-Achsen instabil

**Deutsch · Reliability Lab 09 · Zuverlässigkeitsexperiment mit Lösung**

Bei gleichen Eigenwerten sind einzelne Richtungen im Unterraum nicht eindeutig. Eine winzige Kovarianzstörung kann eine Achse stark drehen, obwohl sich die Matrix kaum ändert.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

## Frage

Wie entstehen ungefähr 45 Grad Drehung?

## Referenzausgabe: Seed 7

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

## Auswertung

Die beiden größten Eigenwerte sind gleich. Die Störung wählt eine andere zulässige Basis derselben Ebene.

## Weiteres Experiment

Erhöhen Sie einen führenden Eigenwert auf 1.2 und vergleichen Sie den Winkel.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/09-pca-eigenvalue-gap.md) · [Sources and scope](../../SOURCES.md)
