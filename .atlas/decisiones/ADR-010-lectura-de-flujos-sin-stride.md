# ADR-010 · Lectura de flujos «sin análisis STRIDE» en la medición

**Estado** — Aprobado (2026-12-22).

## Contexto

[ADR-003](ADR-003-flujos-sin-stride.md) permite declarar un flujo «sin análisis STRIDE» con su razón, y deja abierta la forma en que `medir_profundidad.py` lo lee ([ADR-009](ADR-009-decisiones-abiertas.md)). Hasta ahora la herramienta contaba como brecha todo flujo sin fila STRIDE, declarado o no. Los patrones del dominio 07 (rama `ola-07-product-security`) declaran esos flujos con el campo `sin_stride` en `arquitectura.json` y repiten la razón en el README («Flujos sin análisis STRIDE»). En `main` ningún patrón lo declara todavía.

## Decisión

- La declaración es el campo `sin_stride` del flujo en `arquitectura.json`: una cadena con la razón.
- Un flujo sin filas STRIDE cuenta como cubierto solo si `sin_stride` es una cadena no vacía (tras quitar espacios). Se suma a la nueva métrica `flujos_sin_stride_declarados` y no a `flujos_sin_stride` ni a `stride_sin_caso`.
- Sin razón, o sin el campo, sigue siendo brecha.
- Un flujo con filas STRIDE y también `sin_stride` cuenta como incoherencia.
- La herramienta no valida la calidad de la razón. Lo hace el revisor de la ola (ADR-003). El riesgo residual sigue visible en el README del patrón.

## Alternativas consideradas

- **Leer la tabla del README.** Frágil: depende del formato del texto. El JSON ya es la fuente de verdad.
- **Dejar de contar estos flujos sin condición.** Permite ocultar brechas con una declaración vacía.

## Consecuencias

- Línea base, antes de fusionar el dominio 07: 94 patrones, 247 flujos sin STRIDE, `flujos_sin_stride_declarados` en 0 y puntaje total 1843,5 (instantánea previa de [brechas.json](evidencia/brechas.json), ver [ranking.md](evidencia/ranking.md)).
- Línea base, con el dominio 07 en `main` (d4fe61a): 214 flujos sin STRIDE, 5 flujos declarados con razón en `sin_stride` (3 patrones: validación en servidor y consultas parametrizadas, firma y verificación por digest, DFD y amenazas por límite de confianza) y puntaje total 1641,5. La baja de 33 flujos sin STRIDE se compone de 5 flujos declarados y del resto por filas STRIDE que el dominio 07 sí aporta. `brechas.json` se regeneró con `--brechas`.
- El puntaje (`PESOS`) no cambia.

Ver también: [ADR-003](ADR-003-flujos-sin-stride.md), [Estándar de profundidad](../visual/Estandar-de-profundidad.md), [índice](README.md).
