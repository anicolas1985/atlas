![ATLAS · Arquitectura de seguridad](../../../../.atlas/visual/domain-04.svg)

[Patrón](README.md)
# Implementación de referencia — Vault

Propuesta, no probada. Requiere motor Database configurado, plugin compatible con la BD, conexión administrativa segregada, rol con instrucciones de creación/revocación ajustadas al motor, autenticación JWT configurada y política de lectura limitada a database/creds/app-role.

Ejemplo de policy HCL (ajustar mount y rol):
```hcl
path "database/creds/app-role" {
  capabilities = ["read"]
}
```
Ejemplo de solicitud (sin secretos reales):
```http
GET /v1/database/creds/app-role
X-Vault-Token: <TOKEN>
```
Respuesta parcial ilustrativa:
```json
{"lease_id":"<LEASE>","lease_duration":900,"renewable":true,"data":{"username":"<USER>","password":"<PASSWORD>"}}
```
La configuración del rol admite default_ttl y max_ttl; comprobar límites efectivos del mount y versión del producto. No copiar instrucciones SQL entre motores. Revisar renovación, cierre de sesiones y revocación con pruebas.

Documentación primaria candidata: [Database API](https://developer.hashicorp.com/vault/api-docs/secret/databases), [JWT Auth](https://developer.hashicorp.com/vault/docs/auth/jwt). Compatibilidad y sintaxis pendientes de revisión formal.