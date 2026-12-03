![ATLAS · Arquitectura de seguridad](../../../../.atlas/visual/domain-04.svg)

[Patrón](README.md)
# Operación

Monitorear errores de autenticación, emisión, renovación y revocación; latencia del gestor y disponibilidad de la BD. Ante falla de emisión, no degradar a credenciales permanentes sin decisión autorizada. Revisar pool de conexiones y expiración antes del TTL. Ante revocación fallida, alertar, contener accesos y verificar sesiones activas con el administrador de BD. Recuperación: comprobar disponibilidad del gestor, conectividad, integridad de configuración y emisión/revocación de prueba. No almacenar secretos en tickets o logs.

Procedimiento orientativo; no es runbook productivo validado.