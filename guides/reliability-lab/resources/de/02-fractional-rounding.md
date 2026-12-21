# Stochastisches Runden gebrochener Zählwerte

**Deutsch · Reliability Lab 02 · Zuverlässigkeitsexperiment mit Lösung**

Abrunden verringert den Mittelwert systematisch. Eine Bernoulli-Ziehung für den Nachkommaanteil erhält den Erwartungswert, fügt aber Zufallsschwankungen hinzu.

## Beispiel ausführen

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 02 --seed 7
```

## Frage

Welche Operation erhält die Werte im Mittel?

## Referenzausgabe: Seed 7

```json
{
  "target": [
    0.2,
    0.7,
    1.4,
    3.8
  ],
  "floor": [
    0.0,
    0.0,
    1.0,
    3.0
  ],
  "randomized_mean": [
    0.202,
    0.70021,
    1.39812,
    3.79941
  ],
  "max_error": 0.0020000000000000018
}
```

## Auswertung

Abrunden ergibt 0,0,1,3. Viele stochastische Rundungen mitteln sich ungefähr zu 0.2,0.7,1.4,3.8.

## Weiteres Experiment

Reduzieren Sie die Wiederholungen von 100000 auf 100 und variieren Sie den Seed.

## Grenzen

Das Beispiel isoliert einen numerischen Mechanismus. Es belegt weder dessen Bedeutung in realen Daten noch eine kausale Deutung und ersetzt nicht die offizielle Bewertung. Bewahren Sie Annahmen, Herkunft und Originaldaten auf.

Maschinell unterstützte, angepasste Ausgabe ohne bestätigte muttersprachliche Prüfung. Korrekturen sind willkommen. Englisch ist die sachliche Referenz; Code und mathematische Werte bleiben unverändert.

[Source code](../../tools/experiments.py) · [Canonical English](../en/02-fractional-rounding.md) · [Sources and scope](../../SOURCES.md)
