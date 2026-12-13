# Adopción: Reference, Current, Target, GAP (plantilla)

[Patrón](../README.md) · [Política](Politica.md) · [Proceso y RACI](Proceso.md) · [Excepciones](Excepciones.md)

> Plantilla no vinculante. **Reference** es lo que propone el patrón; **Current** lo completa la organización con evidencia; **Target** lo decide la organización; **GAP** es la diferencia y su plan. Los valores de Reference son hipótesis de laboratorio.

Estados sugeridos de Current: *Cumple · Cumple parcial · No cumple · No aplica · Sin evidencia*.

| Req. | Reference (patrón) | Current (organización) | Target | GAP y plan | Evidencia | Responsable |
|---|---|---|---|---|---|---|
| R1 | authorization code con PKCE S256, redirect URI exacta | Por completar | Por completar | Por completar | V11 | Por asignar |
| R2 | access token de 300 s | Por completar | Por completar | Por completar | V22 | Por asignar |
| R3 | solo RS256, `iss` y `aud` verificados, tolerancia de 30 s | Por completar | Por completar | Por completar | V02, V12 | Por asignar |
| R4 | clave desconocida rechazada, caché JWKS de 300 s | Por completar | Por completar | Por completar | V08, V23 | Por asignar |
| R5 | cuota 60/min por sujeto, timeout 2000 ms, límites de tamaño | Por completar | Por completar | Por completar | V05, V12, V16 | Por asignar |
| R6 | solo GET, CORS vacío, cabeceras de seguridad | Por completar | Por completar | Por completar | V13, V17 | Por asignar |
| R7 | autorización por objeto, tenant del contexto verificado, denegar por defecto | Por completar | Por completar | Por completar | V03, V09 | Por asignar |
| R8 | respuesta solo `id` y `name`, errores genéricos | Por completar | Por completar | Por completar | V04, V17 | Por asignar |
| R9 | backend sin acceso desde internet | Por completar | Por completar | Por completar | V10 | Por asignar |
| R10 | consultas parametrizadas, filtro por tenant, rol de solo lectura, TLS 1.3 con verificación | Por completar | Por completar | Por completar | V14, V21 | Por asignar |
| R11 | telemetría sin tokens ni contenido, retención de 90 días | Por completar | Por completar | Por completar | V15, V20 | Por asignar |
| R12 | inventario publicado, 410 en versiones retiradas | Por completar | Por completar | Por completar | V18 | Por asignar |

## Cómo usarla
1. Copiar esta tabla al expediente de la API de la organización.
2. Completar Current con evidencia de los casos de [Validación](../Validacion.md).
3. Si Target difiere de Reference, registrarlo y, si baja un requisito, abrir una [excepción](Excepciones.md).
4. Revisar el GAP en cada revisión periódica ([P2](Proceso.md#p2-revisión-periódica)).
