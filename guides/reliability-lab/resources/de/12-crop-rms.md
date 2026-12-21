# Beschneiden verändert RMS ohne biologisches Wachstum

**Deutsch · Reliability Lab 12 · Zuverlässigkeitsexperiment mit Lösung**

Der RMS-Radius beschreibt die beobachtete Wolke um ihren Schwerpunkt. Ein zentraler Ausschnitt entfernt entfernte Punkte, ohne die behaltenen Zellen zu bewegen.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

## Frage

Warum ist der beschnittene Radius kleiner?

## Referenzausgabe: Seed 7

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

## Auswertung

Punkte jenseits von Abstand 1.5 werden ausgeschlossen. Es wurde keine Entwicklung simuliert; die Differenz ist rein beobachtungsbedingt.

## Weiteres Experiment

Beschneiden Sie nur eine Seite und berechnen Sie Schwerpunkt und Radius neu.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/12-crop-rms.md) · [Sources and scope](../../SOURCES.md)
