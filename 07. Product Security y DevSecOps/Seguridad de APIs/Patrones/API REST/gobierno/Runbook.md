# Runbook operativo de API REST (borrador propuesto)

[Patrón](../README.md) · [Política](Politica.md) · [Proceso y RACI](Proceso.md) · [Excepciones](Excepciones.md) · [Adopción](Adopcion.md)

> Borrador propuesto. Es una guía de operación para los escenarios de fallo ya descritos en el patrón. Los contactos, umbrales de alerta y canales se completan en la organización. No se han ejecutado estos procedimientos.

Principio: ante la duda, denegar. Ninguna medida de recuperación debe relajar R1, R3, R7 ni R9.

## Escenarios

### E1. Clave desconocida (`kid`) o JWKS no disponible
- **Síntoma:** aumento de 401 con motivo de clave desconocida.
- **Qué NO hacer:** aceptar claves de un origen arbitrario ni desactivar la verificación de firma.
- **Pasos:** confirmar si hubo rotación autorizada ([P3](Proceso.md#p3-rotación-de-claves-de-firma)); verificar que el JWKS del Authorization Server responda; esperar la actualización de caché según el parámetro *Caché del JWKS*.
- **Escala a:** dueño del Authorization Server.
- **Verificación:** [V08](../Validacion.md#v08), [V23](../Validacion.md#v23).

### E2. PDP no disponible
- **Síntoma:** respuestas denegadas por falla de decisión.
- **Comportamiento esperado:** no se concede acceso protegido (parámetro *Decisión por defecto*).
- **Pasos:** restablecer el PDP; no habilitar un modo permisivo.
- **Escala a:** Plataforma y dueño de la API.
- **Verificación:** [V09](../Validacion.md#v09).

### E3. Base de datos no disponible
- **Síntoma:** respuestas 503.
- **Pasos:** restablecer la base; confirmar que el error devuelto sigue siendo genérico y que las consultas conservan el filtro por tenant al volver.
- **Verificación:** [V17](../Validacion.md#v17), [V21](../Validacion.md#v21).

### E4. Rechazos 429 sostenidos
- **Síntoma:** muchos 429 de un sujeto o de varios.
- **Pasos:** distinguir uso legítimo de abuso; si es legítimo, abrir una excepción ([Excepciones](Excepciones.md)); no subir la cuota de forma global.
- **Verificación:** [V05](../Validacion.md#v05).

### E5. Pérdida de telemetría
- **Síntoma:** alerta de pérdida de cobertura de la fuente de eventos.
- **Pasos:** restaurar el envío; evaluar el periodo sin visibilidad y registrar el hueco.
- **Escala a:** SOC y Seguridad de la información.
- **Verificación:** [V07](../Validacion.md#v07).

### E6. Llamadas a una versión retirada
- **Síntoma:** respuestas 410 de consumidores que no migraron.
- **Pasos:** identificar a los consumidores y coordinar la migración con el dueño de la API; no reactivar la versión sin una excepción.
- **Verificación:** [V18](../Validacion.md#v18).

### E7. Sospecha de exposición de un token
- **Pasos:** revocar la sesión o el cliente en el Authorization Server; recordar que el JWT ya emitido es válido hasta su vencimiento (ver [Riesgo residual y límites](../README.md#riesgo-residual-y-límites)); no copiar el token a tickets ni a chats.
- **Escala a:** Seguridad de la información.

## Plantilla de registro de incidente
Fecha y hora · Escenario · Impacto · Acciones tomadas · Parámetro afectado · Lección aprendida · Cambio propuesto a la política. Sin datos personales ni credenciales.
