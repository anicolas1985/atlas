# ADR-010 · Lectura de flujos «sin análisis STRIDE» en la medición

**Estado** — Propuesto para revisión.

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

- Línea base: en `main` ningún patrón declara `sin_stride`, así que el ranking y los totales de [ranking.md](evidencia/ranking.md) no cambian (247 flujos sin STRIDE). `brechas.json` se regeneró y solo agrega la clave `flujos_sin_stride_declarados` (0 en los 94 patrones). Los valores cambiarán cuando se fusione el dominio 07: sus flujos declarados dejarán de contarse como brecha.
- El puntaje (`PESOS`) no cambia.

Ver también: [ADR-003](ADR-003-flujos-sin-stride.md), [Estándar de profundidad](../visual/Estandar-de-profundidad.md), [índice](README.md).
