# Recortar cambia el radio RMS sin crecimiento biológico

**Español · Reliability Lab 12 · Ejercicio de fiabilidad con solución**

El radio RMS describe la nube observada respecto a su centro. Un recorte central elimina puntos distantes y reduce el radio aunque ninguna célula retenida se mueva.

## Ejecutar el ejemplo

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

## Pregunta

¿Por qué disminuye el radio de la nube recortada?

## Resultado de referencia: semilla 7

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

## Interpretación

El recorte excluye puntos a distancia mayor de 1.5. No se simuló desarrollo: la diferencia procede únicamente de la observación.

## Pruebe otra situación

Recorte un solo lado, vuelva a centrar y compare centro y radio.

## Límites

El ejemplo aísla un mecanismo numérico. No demuestra su importancia en un conjunto de datos real, no identifica efectos causales y no sustituye al evaluador oficial. Valide las decisiones con datos permitidos y conserve las hipótesis y la procedencia.

Edición adaptada con asistencia automática, sin revisión certificada de un hablante nativo. Se agradecen correcciones. El inglés es la fuente factual de referencia; el código y los valores matemáticos se conservan.

[Source code](../../tools/experiments.py) · [Canonical English](../en/12-crop-rms.md) · [Sources and scope](../../SOURCES.md)
