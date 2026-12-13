# Gestión de excepciones de API REST (borrador propuesto)

[Patrón](../README.md) · [Política](Politica.md) · [Proceso y RACI](Proceso.md) · [Runbook](Runbook.md) · [Adopción](Adopcion.md)

> Borrador propuesto. Los plazos y aprobadores se completan en la organización.

## Reglas
1. Toda desviación de un requisito de la [Política](Politica.md) necesita una excepción aprobada y registrada antes de publicar.
2. **No admiten excepción:** R1 (flujo OAuth y PKCE), R3 (validación de token), R7 (autorización por objeto y tenant) y R9 (acceso directo al backend).
3. Una excepción es temporal. Plazo máximo propuesto: 90 días, renovable una vez con nueva aprobación. Los plazos reales se fijan por organización.
4. Cada excepción lleva un control compensatorio y una condición de cierre.

## Registro de excepción (plantilla)

| Campo | Contenido |
|---|---|
| Identificador | EXC-API-REST-0000 |
| Requisito y parámetro afectados | Por ejemplo R5 · *Cuota por sujeto* |
| Valor de la política / valor solicitado | Por completar |
| Justificación y riesgo | Por completar |
| Control compensatorio | Por completar y verificable con un caso de [Validación](../Validacion.md) |
| Solicitante / Dueño de la API | Por asignar |
| Aprobador (Seguridad de la información) | Por asignar |
| Fecha de alta y vencimiento | Por completar |
| Condición de cierre | Por completar |
| Evidencia | Enlace a la evidencia del control compensatorio, sin secretos |

## Flujo
1. El dueño de la API presenta la solicitud con el riesgo y el control compensatorio.
2. Seguridad de la información evalúa el riesgo residual y aprueba, condiciona o rechaza.
3. Se registra la excepción y se informa al SOC para que la vigile.
4. Cada revisión periódica ([P2](Proceso.md#p2-revisión-periódica)) verifica vencimientos y renueva o cierra.
5. Al vencer sin renovación, el parámetro vuelve al valor de la política.

## Ejemplo ilustrativo (ficticio)
Un consumidor interno necesita una cuota por sujeto mayor durante una migración. Se solicita temporalmente un valor mayor al de laboratorio; el control compensatorio es el monitoreo del SOC sobre los rechazos 429 y el caso [V05](../Validacion.md#v05) repetido al cierre. Los números reales no se fijan aquí.
