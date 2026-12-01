# SP-026 · Entorno PCI completo

**Área:** [CA-01 · Gobierno, riesgo y cumplimiento](https://github.com/anicolas1985/atlas/tree/FINAL/_interno/esqueleto-osa/fundamentos) · **Controles en el sitio:** 32

> Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna propia en ATLAS, no es traducción. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

## Por qué importa

Si guardamos, procesamos o transmitimos datos de tarjetas, el alcance del entorno de datos de tarjetas es lo primero que hay que definir bien. Cuanto más grande el alcance, más caro es cumplir.

## Qué mirar

- Alcance del entorno de datos de tarjetas delimitado y documentado.
- Segmentación probada, no solo diseñada.
- Cifrado y gestión de claves con custodia clara.
- Gestión de vulnerabilidades y control de cambios sobre todo el entorno.

## Evidencia que pedimos

- Diagrama y inventario del alcance.
- Resultados de pruebas de segmentación.
- Registros de cambios y de escaneo de vulnerabilidades.

## Áreas de control clave

| Área | Controles NIST |
|---|---|
| Segmentación de red y protección de bordes | SC-07, CA-07 |
| Cifrado de datos de titulares y claves | SC-12, SC-13, SC-09 |
| Control de acceso y privilegio mínimo | AC-02, AC-06, AC-18, AC-19 |
| Registro de auditoría | AU-02, AU-06, AU-08, AU-09 |
| Vulnerabilidades e integridad del sistema | RA-05, SI-02 a SI-07 |
| Acceso físico y protección de medios | PE-03, PE-07, MP-03, MP-06 |
| Evaluación de riesgos, cambios e inventario | RA-03, CM-02, CM-03, CM-08, IR-01, PS-03 |

Original: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-026/) · [Ficha del repositorio](https://github.com/anicolas1985/atlas/blob/FINAL/osa/patrones/SP-026/README.md)

[Volver a la área](https://github.com/anicolas1985/atlas/tree/FINAL/_interno/esqueleto-osa/fundamentos)
