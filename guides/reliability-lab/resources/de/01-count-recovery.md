# Wann normalisierte Expression Molekülzahlen nicht bestimmt

**Deutsch · Reliability Lab 01 · Zuverlässigkeitsexperiment mit Lösung**

CP10K entfernt die Zeilensumme. Teilen positive Zählwerte einen ganzzahligen Faktor, entspricht der kleinste normalisierte positive Wert nicht notwendigerweise einem Molekül.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 01 --seed 7
```

## Frage

Warum wird die erste Zeile falsch rekonstruiert?

## Referenzausgabe: Seed 7

```json
{
  "input_counts": [
    [
      2.0,
      4.0,
      8.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "recovered_counts": [
    [
      1.0,
      2.0,
      4.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "exact_rows": 1,
  "lesson": "Normalization loses a common integer factor."
}
```

## Auswertung

[2,4,8] und [1,2,4] haben dieselben Anteile. Der gemeinsame Faktor geht verloren. [1,3,5] enthält hier ein einzelnes Molekül.

## Weiteres Experiment

Vergleichen Sie [3,6,12] mit [1,6,12].

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/01-count-recovery.md) · [Sources and scope](../../SOURCES.md)
