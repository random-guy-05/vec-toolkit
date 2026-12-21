# Normalizar y mezclar no son operaciones conmutativas

**Español · Reliability Lab 05 · Ejercicio de fiabilidad con solución**

Mezclar recuentos antes de normalizar difiere de promediar expresiones logarítmicas ya normalizadas. El tamaño de biblioteca y log1p introducen no linealidades; cada orden representa una hipótesis distinta.

## Ejecutar el ejemplo

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 05 --seed 7
```

## Pregunta

¿Por qué difieren dos puntos medios con peso 0.5?

## Resultado de referencia: semilla 7

```json
{
  "normalize_after_mix": [
    9.115140186122302,
    6.813544494621113
  ],
  "mix_after_normalize": [
    4.6052201834882585,
    4.6052201834882585
  ],
  "difference": 5.0215609817365605
}
```

## Interpretación

Las filas [10,0] y [0,1] tienen totales diferentes. Normalizar primero elimina esa diferencia; mezclar los logaritmos añade otra no linealidad.

## Pruebe otra situación

Iguale los totales de ambas filas y compruebe qué diferencia persiste.

## Límites

El ejemplo aísla un mecanismo numérico. No demuestra su importancia en un conjunto de datos real, no identifica efectos causales y no sustituye al evaluador oficial. Valide las decisiones con datos permitidos y conserve las hipótesis y la procedencia.

Edición adaptada con asistencia automática, sin revisión certificada de un hablante nativo. Se agradecen correcciones. El inglés es la fuente factual de referencia; el código y los valores matemáticos se conservan.

[Source code](../../tools/experiments.py) · [Canonical English](../en/05-normalization-order.md) · [Sources and scope](../../SOURCES.md)
