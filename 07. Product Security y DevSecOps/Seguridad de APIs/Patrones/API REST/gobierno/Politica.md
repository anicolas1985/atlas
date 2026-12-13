# Política de seguridad de API REST (borrador propuesto)

[Patrón](../README.md) · [Proceso y RACI](Proceso.md) · [Excepciones](Excepciones.md) · [Runbook](Runbook.md) · [ADR-0001](ADR-0001.md) · [ADR-0002](ADR-0002.md) · [Adopción](Adopcion.md)

> Borrador propuesto, no aprobado ni vinculante. Los valores son hipótesis de laboratorio. Cada organización fija los suyos y asigna los roles. Esta política deriva de la [parametría](../README.md#parametría-fundamentada-según-marcos) del patrón; no agrega requisitos nuevos.

| Campo | Valor |
|---|---|
| Estado | Borrador propuesto |
| Versión | 0.2 |
| Dueño de la política | Por asignar |
| Aprobador | Por asignar |
| Próxima revisión | Por asignar (propuesta: cada 12 meses o ante un cambio de arquitectura) |

## 1. Propósito
Proteger las API REST de lectura de recursos por tenant que consumen clientes interactivos con un token de acceso, de modo que cada solicitud sea autenticada, autorizada por objeto, limitada y trazable.

## 2. Alcance
Aplica a las API del alcance del patrón. No aplica a servicio a servicio, GraphQL, gRPC, webhooks ni refresh tokens (ver [Riesgo residual y límites](../README.md#riesgo-residual-y-límites)).

## 2.1 Relación con la política de dominio
Esta política **aplica** [POL-APP-001](../../../../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) a la arquitectura de este patrón. No la reemplaza ni agrega autoridad propia: si hubiera contradicción, rige POL-APP-001 y se corrige este documento ([ADR-0002](ADR-0002.md)).

| Compromiso de POL-APP-001 | Cómo lo concreta este patrón |
|---|---|
| POL-01 Registro de aplicaciones y versiones | R12; [P1](Proceso.md#p1-alta-o-cambio-de-una-api) |
| POL-02 Evaluar riesgo antes de publicar | [P1](Proceso.md#p1-alta-o-cambio-de-una-api) y [Adopción](Adopcion.md) |
| POL-03 Identidad y permisos según recurso | R1, R3, R7 |
| POL-04 Protección y minimización de datos | R8, R10 |
| POL-05 Limitar consumo de recursos | R5 |
| POL-06 Registro y monitoreo | R11; [Runbook E5](Runbook.md#e5-pérdida-de-telemetría) |
| POL-07 Verificar antes y durante la operación | [Validacion.md](../Validacion.md) y `pruebas/` |
| POL-08 Desvíos con aceptación de riesgo | [Excepciones](Excepciones.md) |
| POL-09 Retiro de versiones | R12; [P4](Proceso.md#p4-retiro-de-una-versión) |
| POL-10 Integraciones externas | Fuera de alcance de este patrón |

## 3. Requisitos
Cada requisito remite al parámetro que lo fija y al caso que lo verifica.

### 3.1 Identidad y emisión de tokens
- **R1.** El flujo debe ser authorization code con PKCE S256 y coincidencia exacta de la redirect URI. No deben usarse el flujo implícito ni el de contraseña. Parámetros: *Flujo OAuth*, *Método PKCE*, *Redirect URI*. Caso: [V11](../Validacion.md#v11).
- **R2.** La vigencia del token de acceso debe ser corta y estar aprobada. Parámetro: *Vigencia del access token* (laboratorio: 300 s). Caso: [V22](../Validacion.md#v22).

### 3.2 Validación en el gateway
- **R3.** El gateway debe aceptar solo los algoritmos permitidos y verificar firma, emisor, audiencia y expiración. Parámetros: *Algoritmos permitidos*, *Emisor y audiencia*, *Tolerancia de reloj*. Casos: [V02](../Validacion.md#v02), [V12](../Validacion.md#v12).
- **R4.** Una clave desconocida debe rechazarse si no es verificable; la caché del JWKS tiene una edad máxima aprobada. Parámetros: *Clave JWKS desconocida*, *Caché del JWKS*. Casos: [V08](../Validacion.md#v08), [V23](../Validacion.md#v23).
- **R5.** Deben aplicarse cuota por sujeto, timeout y límites de encabezado, cuerpo y página. Parámetros: *Cuota por sujeto*, *Timeout de solicitud*, *Tamaño máximo de encabezados*, *Tamaño máximo del cuerpo*, *Tamaño máximo de página*. Casos: [V05](../Validacion.md#v05), [V12](../Validacion.md#v12), [V16](../Validacion.md#v16).
- **R6.** Solo los métodos publicados, con la lista de orígenes CORS vacía por defecto y las cabeceras de seguridad. Parámetros: *Métodos HTTP permitidos*, *Orígenes CORS permitidos*, *Cabeceras de seguridad*. Casos: [V13](../Validacion.md#v13), [V17](../Validacion.md#v17).

### 3.3 Autorización y datos
- **R7.** El backend debe autorizar por objeto, tomar el tenant del contexto de identidad verificado y denegar por defecto. Parámetros: *Autorización por objeto*, *Origen del tenant*, *Decisión por defecto*. Casos: [V03](../Validacion.md#v03), [V09](../Validacion.md#v09).
- **R8.** La respuesta debe limitarse a los campos permitidos y los errores deben ser genéricos. Parámetros: *Respuesta permitida*, *Detalle de errores*. Casos: [V04](../Validacion.md#v04), [V17](../Validacion.md#v17).
- **R9.** El backend no debe ser accesible desde internet. Parámetro: *Acceso directo desde internet*. Caso: [V10](../Validacion.md#v10).
- **R10.** Las consultas deben estar parametrizadas, filtradas por tenant y ejecutarse con un rol de solo lectura sobre el recurso; la conexión debe verificar al par. Parámetros: *Consultas parametrizadas*, *Filtro por tenant*, *Rol de la base*, *TLS preferido y verificación de pares*. Casos: [V14](../Validacion.md#v14), [V21](../Validacion.md#v21).

### 3.4 Registro y gobierno
- **R11.** Los eventos deben registrar identificadores, decisión y motivo, y excluir credenciales, tokens, `code_verifier` y contenido. La retención debe ser la aprobada. Parámetros: *Datos excluidos de la telemetría*, *Retención de eventos*. Casos: [V15](../Validacion.md#v15), [V20](../Validacion.md#v20).
- **R12.** Debe existir un inventario de API publicado y las versiones retiradas deben responder 410. Parámetros: *Inventario de APIs*, *Retiro de versiones*. Caso: [V18](../Validacion.md#v18).

## 4. Requisitos que no admiten excepción
R1, R3, R7 y R9 no pueden exceptuarse (ver [Excepciones](Excepciones.md)).

## 5. Roles
Ver [Proceso y RACI](Proceso.md#raci).

## 6. Cumplimiento y revisión
Se verifica con los casos de [Validación](../Validacion.md) y con la política como código sobre [config.yaml](../config.yaml). La política se revisa en la fecha acordada y ante cualquier cambio del patrón.
