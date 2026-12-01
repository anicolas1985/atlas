# Esqueleto de Open Security Architecture (OSA) en ATLAS

Estructura del sitio de referencia, tal como se ve en el sitio y en el repositorio. Los números de patrones provienen de las capturas del sitio; CA-13 no aparece en ellas. Título de capas y áreas en español según `osa/capacidades/`.

Fuente: [opensecurityarchitecture.org](https://www.opensecurityarchitecture.org/), CC BY-SA 4.0.

## Fundamentos
- **CA-01 · Gobierno, riesgo y cumplimiento** (4 patrones)
- **CA-02 · Seguridad humana y organizacional** (2 patrones)
- **CA-03 · Cadena de suministro y terceros** (1 patrón)

## Protección
- **CA-04 · Identidad y accesos** (5 patrones)
- **CA-05 · Dispositivos y endpoints** (5 patrones)
- **CA-06 · Redes e infraestructura** (5 patrones)
- **CA-07 · Aplicaciones y APIs** (6 patrones)
- **CA-08 · Datos e información** (5 patrones)
- **CA-09 · Cloud y plataformas** (2 patrones)
- **CA-10 · IA y agentes** (4 patrones)

## Operación
- **CA-11 · Detección y operaciones de seguridad** (5 patrones)
- **CA-12 · Respuesta a incidentes y continuidad** (2 patrones)
- **CA-13 · Continuidad y recuperación de TI** (patrones no visibles en las capturas)

## Catálogo de controles

317 controles NIST SP 800-53 Rev 5, agrupados en 20 familias (17 retirados por NIST y marcados en el sitio).

| Familia | Nombre (ES) | Controles |
|---|---|---|
| AC | Control de acceso | 25 |
| AT | Concientización y formación | 6 |
| AU | Auditoría y rendición de cuentas | 16 |
| CA | Evaluación, autorización y monitoreo | 9 |
| CM | Gestión de la configuración | 14 |
| CP | Planificación de contingencia | 13 |
| IA | Identificación y autenticación | 13 |
| IR | Respuesta a incidentes | 9 |
| MA | Mantenimiento | 7 |
| MP | Protección de medios | 8 |
| PE | Protección física | 23 |
| PL | Planificación | 11 |
| PM | Gestión del programa | 32 |
| PS | Seguridad del personal | 9 |
| PT | Privacidad y tratamiento de datos personales | 8 |
| RA | Evaluación de riesgos | 10 |
| SA | Adquisición de sistemas y servicios | 19 |
| SC | Protección de sistemas y comunicaciones | 50 |
| SI | Integridad de sistemas e información | 23 |
| SR | Riesgo de cadena de suministro | 12 |

Cada control tiene su ficha con patrones que lo usan y mapeos a más de 70 marcos. Las secciones **Marcos** y **Fundamentos** del sitio existen, pero no se incluyeron todavía en este esqueleto.

## Estado de este esqueleto

- Fundamentos: completo en español ([fundamentos.md](fundamentos.md)).
- Protección: completo en español, 7 áreas y 32 patrones ([proteccion.md](proteccion.md)).
- Operación: completo en español, CA-11 y CA-12 con 7 patrones ([operacion.md](operacion.md)). CA-13 sin patrones.
- Controles y marcos: estructura registrada, sin contenido en español.

Licencia y atribución: [ATRIBUCION.md](ATRIBUCION.md).
