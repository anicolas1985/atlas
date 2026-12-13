# Excepciones y aceptación de riesgo

[Seguridad de APIs](README.md) · [Política](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Lineamiento](Lineamiento.md) · [Estándar](Estandar.md) · [Arquitectura](Arquitectura.md) · [Ingeniería](Ingenier%C3%ADa.md) · [Trazabilidad](Trazabilidad.md) · [Excepciones](Excepciones.md)

> **Borrador 0.1 · 12 de diciembre de 2026.** Pendiente de revisión y aprobación. Sin vigencia corporativa.

## Cuándo abrir una solicitud

Si el requisito aplica y el servicio necesita operar con una brecha, documentar la decisión antes de la promoción. Una exclusión por alcance se justifica en la matriz. La falta de una prueba mantiene el resultado pendiente.

1. El dueño del servicio registra la brecha y propone una fecha de corrección.
2. Seguridad revisa el escenario, el impacto y la evidencia del control compensatorio.
3. La autoridad de riesgo designada acepta o rechaza el riesgo residual y fija alcance y vencimiento. El solicitante no aprueba su propia solicitud.
4. Operaciones supervisa las condiciones. Si cambian o vence el plazo, la excepción pierde vigencia. Escalar para corregir, restringir el servicio o solicitar una nueva evaluación.
5. Calidad verifica la corrección y adjunta el resultado. Riesgo registra el cierre y actualiza la matriz.

## Ficha para el registro autorizado

| Campo | Contenido requerido |
|---|---|
| Identidad | ID único, fecha, estado y dueño |
| Alcance | Servicio, entorno, versión, operación y criterio STD-API |
| Justificación | Desvío, alternativas evaluadas y motivo de la decisión |
| Riesgo | Datos afectados, probabilidad, impacto y exposición residual |
| Compensación | Control temporal, prueba, evidencia protegida y responsable |
| Resolución | Aprobador, decisión, condiciones, fecha y vencimiento |
| Seguimiento | Monitoreo, próxima revisión, plan, responsable y fecha objetivo |
| Cierre | Nueva prueba, evidencia, fecha y revisor |

Conservar las resoluciones en el sistema autorizado. Referenciar solo el ID en la matriz. No hay excepciones concedidas por este documento.
