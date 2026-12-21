# El sesgo al recortar un desplazamiento aditivo

**Español · Reliability Lab 03 · Ejercicio de fiabilidad con solución**

Restar una constante y limitar los resultados a cero no equivale a restarla de la media. Los ceros no pueden disminuir y, por ello, la transformación introduce una desviación respecto al objetivo aritmético.

## Ejecutar el ejemplo

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

## Pregunta

¿La media disminuye exactamente 0.5?

## Resultado de referencia: semilla 7

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

## Interpretación

No. El recorte elimina parte de la disminución prevista y deja una media mayor que la media objetivo.

## Pruebe otra situación

Cambie la proporción de ceros y mida la diferencia entre la media prevista y la obtenida.

## Límites

El ejemplo aísla un mecanismo numérico. No demuestra su importancia en un conjunto de datos real, no identifica efectos causales y no sustituye al evaluador oficial. Valide las decisiones con datos permitidos y conserve las hipótesis y la procedencia.

Edición adaptada con asistencia automática, sin revisión certificada de un hablante nativo. Se agradecen correcciones. El inglés es la fuente factual de referencia; el código y los valores matemáticos se conservan.

[Source code](../../tools/experiments.py) · [Canonical English](../en/03-clipping-bias.md) · [Sources and scope](../../SOURCES.md)
