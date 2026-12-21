# Ein ungemessenes Gen ist keine gemessene Null

**Deutsch · Reliability Lab 19 · Zuverlässigkeitsexperiment mit Lösung**

Das Auffüllen eines fehlenden Gens mit null verbirgt, ob überhaupt gemessen wurde. Eine Messmaske erhält diese Unterscheidung vor der Imputation.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## Frage

Welche Information geht beim stillen Auffüllen verloren?

## Referenzausgabe: Seed 7

```json
{
  "measured_zero": {
    "gene": "G",
    "measured": true,
    "value": 0
  },
  "absent_panel_gene": {
    "gene": "G",
    "measured": false,
    "value": null
  },
  "zero_fill_cannot_preserve_measurement_status": true
}
```

## Auswertung

Der Messstatus. Das Beispiel erhält measured und verwendet null für einen ungemessenen Wert.

## Weiteres Experiment

Ergänzen Sie einen prozessbedingt fehlenden Wert und unterscheiden Sie drei Fälle.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
