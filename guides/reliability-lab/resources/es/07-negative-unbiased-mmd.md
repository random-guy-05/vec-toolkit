# Una estimación insesgada de MMD puede ser negativa

**Español · Reliability Lab 07 · Ejercicio de fiabilidad con solución**

La distancia poblacional cuadrática del núcleo es no negativa, pero su estimador insesgado elimina términos diagonales y puede ser negativo en muestras pequeñas. El estimador sesgado incluye esos términos.

## Ejecutar el ejemplo

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## Pregunta

¿Por qué tienen signos diferentes los estimadores?

## Resultado de referencia: semilla 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## Interpretación

La corrección diagonal cambia el resultado finito. Un valor estimado negativo no significa que la distancia poblacional sea negativa.

## Pruebe otra situación

Aleje la segunda muestra manteniendo fijo el núcleo y observe ambos estimadores.

## Límites

El ejemplo aísla un mecanismo numérico. No demuestra su importancia en un conjunto de datos real, no identifica efectos causales y no sustituye al evaluador oficial. Valide las decisiones con datos permitidos y conserve las hipótesis y la procedencia.

Edición adaptada con asistencia automática, sin revisión certificada de un hablante nativo. Se agradecen correcciones. El inglés es la fuente factual de referencia; el código y los valores matemáticos se conservan.

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
