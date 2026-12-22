# ADR-002 · Rúbrica de rigor «API REST» y su medición

**Estado** — Propuesto para revisión. La aprobación formal es del dueño de ATLAS.

## Contexto

El patrón [API REST](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Patrones/API%20REST/README.md) es el único de nivel A en [Estandar-de-profundidad.md](../visual/Estandar-de-profundidad.md). Los otros 93 patrones comparten estructura de página pero no profundidad. La medición del 2026-12-21 ([ranking.md](evidencia/ranking.md), datos crudos en [brechas.json](evidencia/brechas.json)) cuenta 640 flujos, 477 parámetros y 458 casos, de los cuales 438 (95 %) son manuales.

## Decisión

1. Adoptar el nivel A de API REST como estándar de calidad para todos los patrones, con los umbrales de `Estandar-de-profundidad.md` (fijados por debajo de API REST a propósito).
2. Medir la brecha con `python3 .atlas/visual/medir_profundidad.py --brechas RUTA.json`. El puntaje es una suma ponderada que ordena; no es un juicio de calidad. Pesos propuestos (`PESOS` en el script, ajustables): flujos sin STRIDE o filas sin caso 3, parámetros sin fundamento 3, incoherencias entre archivos 3, parámetros sin contrastar 2, citas sospechosas 1,5, fuentes no registradas 1, hipótesis 1, casos manuales 0,5.
3. Cada ola vuelve a medir y reporta el antes y el después.
4. Regla contra el relleno: cada parámetro o caso nuevo se deriva de una amenaza STRIDE o de un riesgo real. Si un patrón no necesita 12 casos, se declara una excepción justificada.

## Alternativas consideradas

- **Revisión manual sin métrica.** No escala a 93 patrones y no permite comparar olas.
- **Exigir paridad exacta con API REST.** API REST es un caso hecho a mano para un protocolo rico; obligaría a inventar relleno en patrones simples.

## Consecuencias

- La medición es estática: lee JSON. No contrasta una cita con el texto real, no sabe qué casos manuales se pueden automatizar de forma honesta y «cita sospechosa» es una heurística que señala dónde mirar.
- La referencia misma puntúa 10,0 (3 hipótesis declaradas y 14 casos manuales). Puntaje cero no es la meta.
- Los pesos son una propuesta. Cambiarlos reordena el ranking pero no el contenido de las olas.

Ver también: [ADR-003](ADR-003-flujos-sin-stride.md), [ADR-004](ADR-004-hipotesis-y-citas.md), [índice](README.md).
