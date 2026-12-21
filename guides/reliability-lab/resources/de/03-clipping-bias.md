# Verzerrung durch Abschneiden additiver Verschiebungen

**Deutsch · Reliability Lab 03 · Zuverlässigkeitsexperiment mit Lösung**

Eine konstante Verschiebung mit anschließendem Abschneiden bei null verschiebt den Mittelwert nicht um genau diese Konstante. Nullwerte können nicht weiter sinken.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Frage

Sinkt der Mittelwert genau um 0.5?

## Referenzausgabe: Seed 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Auswertung

Nein. Das Abschneiden entfernt einen Teil der vorgesehenen Abnahme. Der tatsächliche Mittelwert liegt über dem Zielwert.

## Weiteres Experiment

Ändern Sie den Nullanteil und messen Sie die Abweichung.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
