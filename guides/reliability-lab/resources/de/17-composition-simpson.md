# Jeder Zelltyp kann steigen, während das Gesamtmittel fällt

**Deutsch · Reliability Lab 17 · Zuverlässigkeitsexperiment mit Lösung**

Das Gesamtmittel hängt von Expression je Typ und Mischung ab. Mehr niedrig exprimierende Zellen können den Gesamteffekt umkehren, obwohl jeder Typ steigt.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 17 --seed 7
```

## Frage

Warum fällt das Gesamtmittel trotz beider Anstiege?

## Referenzausgabe: Seed 7

```json
{
  "type_means_before": [
    1.0,
    8.0
  ],
  "type_means_after": [
    2.0,
    9.0
  ],
  "aggregate_before": 7.3,
  "aggregate_after": 2.7
}
```

## Auswertung

Die Mischung verschiebt sich zu niedrig exprimierenden Zellen. Dieser Kompositionseffekt überwiegt die Änderungen innerhalb der Typen.

## Weiteres Experiment

Halten Sie die Anteile konstant und rechnen Sie erneut.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/17-composition-simpson.md) · [Sources and scope](../../SOURCES.md)
