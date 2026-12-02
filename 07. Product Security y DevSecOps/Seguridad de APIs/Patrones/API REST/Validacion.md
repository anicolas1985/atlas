# Validación — API REST

[Arquitectura](README.md) · [Configuración](config.yaml)

Todos los casos son propuestas para un laboratorio autorizado. Estado: no ejecutados. Scripts: [pruebas/lab/test_v01_v10.py](pruebas/lab/test_v01_v10.py) (V01–V06 automatizados, V07–V10 manuales) y [pruebas/test_politica_config.py](pruebas/test_politica_config.py) (verificación estática de `config.yaml`).

| ID | Preparación y estímulo | Criterio esperado | Evidencia |
|---|---|---|---|
| V01 | Usuario A con scope y objeto del tenant A | 200, solo id y name | Respuesta y eventos F10 |
| V02 | Token vencido, audiencia distinta, algoritmo no permitido o firma inválida | 401, sin consulta a backend | Evento de gateway y ausencia de operación |
| V03 | Token válido tenant A solicita objeto del tenant B | 404 uniforme sin datos | Evento backend, respuesta y verificación de consulta |
| V04 | Objeto con atributos internos adicionales | No aparecen en JSON | Validación de esquema OpenAPI |
| V05 | Superar cuota configurada de laboratorio | 429 y límite efectivo por sujeto | Conteo y eventos |
| V06 | Ruta no publicada | 404 y no acceso a backend | Catálogo y evidencia de routing |
| V07 | Interrumpir fuente F10 en laboratorio | Alerta de pérdida de cobertura dentro del objetivo definido | Registro SIEM |
| V08 | kid desconocido con JWKS indisponible | Rechazo sin aceptar clave de origen arbitrario | Evento de gateway |
| V09 | PDP indisponible | No se concede acceso protegido | Respuesta y evento |
| V10 | Intento de acceso directo al backend desde red externa de laboratorio | No alcanzable | Prueba de conectividad autorizada |

```mermaid
flowchart TD
 A["Preparar identidades y objetos sintéticos"] --> B["Ejecutar V01 a V10"]
 B --> C["Capturar respuesta, configuración y F10"]
 C --> D{"Coincide con criterio"}
 D -->|Sí| E["Registrar evidencia"]
 D -->|No| F["Hallazgo, remediación y retest"]
```

No registrar credenciales reales. Guardar versión de contrato y configuración, fecha, ejecutor y artefactos protegidos.
