# Guía de ingeniería: OIDC, sesiones y WebAuthn

**Estado:** propuesta, no paquete aprobado ni despliegue validado.

## Antes de implementar

Responder [preguntas rectoras](../../00-fundamentos/preguntas-rectoras.md) y elegir [arquitectura](../README.md). Identificar responsables, dependencias y fronteras.

## Diseño e implementación

Identificar RP, IdP y tipo de cliente; usar Authorization Code con PKCE cuando corresponda. Validar emisor, audiencia, expiración y algoritmo mediante biblioteca mantenida; documentar revocación, recuperación y límites. No registrar tokens completos.

## Validación

| Caso | Resultado esperado |
|---|---|
| Validación JWT incorrecta | Token con algoritmo no admitido o audiencia ajena rechazado |
| Abuso de recuperación | Recuperación no autorizada no modifica autenticador |
| Persistencia vía refresh token | Token revocado no permite renovar sesión |

Ejecutar en ambiente autorizado, conservar resultado esperado/observado y evidencia minimizada; versionar configuración y pruebas. Definir reversión y repetir pruebas cuando cambien permisos o fronteras.

[Mapa de amenazas](../../compartidos/amenazas-y-pruebas.md) · [OSA SP-032](https://www.opensecurityarchitecture.org/patterns/sp-032/) · [Dominio](../../README.md)
