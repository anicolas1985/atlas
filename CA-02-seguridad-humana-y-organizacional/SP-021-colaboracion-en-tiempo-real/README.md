# SP-021 · Colaboración en tiempo real

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 19

## Arquitectura

Plataformas de colaboración con invitados externos, acceso condicionado y retención definida. La frontera es la sesión o el espacio compartido con alguien de afuera.

### Componentes y decisiones

- Invitados externos con aprobación y vencimiento.
- Controles de compartir pantalla, grabar y descargar según la clasificación.
- Retención y eliminación de conversaciones y archivos definidas.
- Monitoreo de accesos anómalos y de compartición externa.

### Controles de referencia

AC-02, AC-17, AC-20, AT-02, AT-03, AU-02, AU-06, AU-09, CA-02, CA-03, CM-03, CP-09, IA-02, IA-04, IR-04, IR-07, RA-03, RA-05, SI-11.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Configurar invitados externos con aprobación y vencimiento.
2. Definir la matriz de permisos por clasificación de información.
3. Configurar retención y eliminación.
4. Activar alertas sobre compartición externa masiva.

## Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST).

```mermaid
flowchart TD
  P["SP-021 · Colaboración en tiempo real"]
  A0["Gestión de cuentas y gobierno de acceso"]
  P --> A0
  A0_C["AC-02<br/>IA-04"]
  A0 --> A0_C
  A1["Acceso remoto y controles de sistemas externos"]
  P --> A1
  A1_C["AC-17<br/>AC-20<br/>CA-03"]
  A1 --> A1_C
  A2["Autenticación y verificación de identidad"]
  P --> A2
  A2_C["IA-02<br/>IA-04"]
  A2 --> A2_C
  A3["Trazas de auditoría y monitoreo"]
  P --> A3
  A3_C["AU-02<br/>AU-06<br/>AU-09"]
  A3 --> A3_C
  A4["Configuración y gestión de cambios"]
  P --> A4
  A4_C["CM-03<br/>CP-09"]
  A4 --> A4_C
  A5["Vulnerabilidades y gestión de riesgo"]
  P --> A5
  A5_C["RA-03<br/>RA-05<br/>CA-02"]
  A5 --> A5_C
  A6["Gestión de incidentes y concientización"]
  P --> A6
  A6_C["IR-04<br/>IR-07<br/>AT-02<br/>AT-03<br/>SI-11"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-021/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
