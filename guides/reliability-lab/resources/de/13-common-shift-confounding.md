# Eine gemeinsame Änderung ist nicht automatisch technisch

**Deutsch · Reliability Lab 13 · Zuverlässigkeitsexperiment mit Lösung**

Der Median über Zelltypen trennt eine gemeinsame Komponente von typabhängigen Resten. Ihre technische Deutung braucht eine zusätzliche Annahme: Gemeinsame Biologie kann gleich aussehen.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

## Frage

Identifiziert die Rechnung eine Ursache?

## Referenzausgabe: Seed 7

```json
{
  "observed_type_deltas": [
    [
      -1.0,
      1.5
    ],
    [
      -1.0,
      -0.5
    ],
    [
      -1.0,
      0.5
    ]
  ],
  "common_component": [
    -1.0,
    0.5
  ],
  "residual": [
    [
      0.0,
      1.0
    ],
    [
      0.0,
      -1.0
    ],
    [
      0.0,
      0.0
    ]
  ],
  "caveat": "Common biology and batch remain confounded without additional assumptions."
}
```

## Auswertung

Nein. Sie rekonstruiert die eingebaute gemeinsame Komponente. Dieselben Werte könnten eine gemeinsame biologische Antwort darstellen.

## Weiteres Experiment

Fügen Sie allen Typen denselben biologischen Effekt hinzu.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/13-common-shift-confounding.md) · [Sources and scope](../../SOURCES.md)
