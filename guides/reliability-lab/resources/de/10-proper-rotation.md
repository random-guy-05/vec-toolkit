# Rotationsanpassung braucht eine Determinantenbedingung

**Deutsch · Reliability Lab 10 · Zuverlässigkeitsexperiment mit Lösung**

Eine freie orthogonale Anpassung kann spiegeln. Eigentliche Rotationen haben Determinante +1 und erhalten die Orientierung. Diese Bedingung ändert den zulässigen Lösungsraum.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 10 --seed 7
```

## Frage

Warum hat die perfekte Anpassung Determinante -1?

## Referenzausgabe: Seed 7

```json
{
  "unconstrained_determinant": -1.0000000000000007,
  "proper_determinant": 1.0000000000000016,
  "unconstrained_error": 6.891658975852732e-15,
  "proper_error": 15.367278961474724
}
```

## Auswertung

Das Ziel spiegelt eine Achse. Eine Spiegelung passt exakt; eine eigentliche Rotation lässt einen Restfehler.

## Weiteres Experiment

Erzeugen Sie das Ziel mit einer bekannten eigentlichen Rotation.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/10-proper-rotation.md) · [Sources and scope](../../SOURCES.md)
