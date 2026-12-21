# Una fracción mayor no implica crecimiento de la población

**Español · Reliability Lab 06 · Ejercicio de fiabilidad con solución**

Las proporciones observadas dependen del campo de visión. Retirar muchas células de un tipo aumenta la fracción de otro tipo aunque su número no cambie. Muestreo y desarrollo pueden producir cambios parecidos.

## Ejecutar el ejemplo

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 06 --seed 7
```

## Pregunta

¿Creció la segunda población?

## Resultado de referencia: semilla 7

```json
{
  "early_counts": [
    900,
    100
  ],
  "late_counts": [
    90,
    100
  ],
  "early_fraction": [
    0.9,
    0.1
  ],
  "late_fraction": [
    0.47368421052631576,
    0.5263157894736842
  ],
  "unchanged_heart_count": true,
  "warning": "A changed observed fraction need not mean more heart cells."
}
```

## Interpretación

No: sigue teniendo 100 células. La primera pasa de 900 a 90 observaciones, por lo que aumenta la fracción de la segunda.

## Pruebe otra situación

Mantenga fijo el total y transfiera células entre poblaciones. Compare los mecanismos.

## Límites

El ejemplo aísla un mecanismo numérico. No demuestra su importancia en un conjunto de datos real, no identifica efectos causales y no sustituye al evaluador oficial. Valide las decisiones con datos permitidos y conserve las hipótesis y la procedencia.

Edición adaptada con asistencia automática, sin revisión certificada de un hablante nativo. Se agradecen correcciones. El inglés es la fuente factual de referencia; el código y los valores matemáticos se conservan.

[Source code](../../tools/experiments.py) · [Canonical English](../en/06-field-of-view-composition.md) · [Sources and scope](../../SOURCES.md)
