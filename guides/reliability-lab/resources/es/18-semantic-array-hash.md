# Igualdad semántica y disposición de almacenamiento

**Español · Reliability Lab 18 · Ejercicio de fiabilidad con solución**

Dos matrices pueden contener los mismos valores en órdenes de memoria diferentes. Convertirlas a una representación contigua y un tipo fijo permite comparar un resumen independiente de esa disposición.

## Ejecutar el ejemplo

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 18 --seed 7
```

## Pregunta

¿Por qué coinciden los resúmenes canónicos?

## Resultado de referencia: semilla 7

```json
{
  "c_layout": true,
  "f_layout": true,
  "semantic_digest_equal": true,
  "warning": "A real semantic hash must also include shape, gene order, cell order and coordinates."
}
```

## Interpretación

Ambas matrices se convierten al mismo tipo y orden antes del hash. Un hash completo también tendría que incluir forma, genes, células y coordenadas.

## Pruebe otra situación

Intercambie columnas de genes y explique qué información debe incluir el resumen.

## Límites

El ejemplo aísla un mecanismo numérico. No demuestra su importancia en un conjunto de datos real, no identifica efectos causales y no sustituye al evaluador oficial. Valide las decisiones con datos permitidos y conserve las hipótesis y la procedencia.

Edición adaptada con asistencia automática, sin revisión certificada de un hablante nativo. Se agradecen correcciones. El inglés es la fuente factual de referencia; el código y los valores matemáticos se conservan.

[Source code](../../tools/experiments.py) · [Canonical English](../en/18-semantic-array-hash.md) · [Sources and scope](../../SOURCES.md)
