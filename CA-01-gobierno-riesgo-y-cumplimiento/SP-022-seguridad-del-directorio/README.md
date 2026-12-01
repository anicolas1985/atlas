# SP-022 · Seguridad del directorio

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 17

## Arquitectura

Canal dedicado para el material del directorio, con identidad fuerte por director, acceso registrado y dispositivos gestionados. La frontera es el canal de distribución; el correo habitual queda fuera.

### Componentes y decisiones

- Canal aprobado con lectura controlada y sin descarga cuando el material lo exige.
- Autenticación fuerte por director, sin secretos compartidos.
- Dispositivos gestionados o flujo de lectura que no deje copias en el equipo.
- Registro de accesos y de cambios de dispositivo.

### Controles de referencia

AC-01, AC-02, AC-03, AC-20, AU-03, AU-08, AU-09, AU-10, AU-11, IA-02, IA-04, IA-05, IA-07, SC-08, SC-09, SC-12, SC-17.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Elegir la plataforma de distribución y configurar lectura controlada.
2. Forzar autenticación fuerte para todos los directores.
3. Definir qué dispositivos se permiten y cómo se gestionan.
4. Activar registro y revisar accesos cada trimestre.

## Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST).

```mermaid
flowchart TD
  P["SP-022 · Seguridad del directorio"]
  A0["Control de acceso y gestión de cuentas"]
  P --> A0
  A0_C["AC-01<br/>AC-02<br/>AC-03"]
  A0 --> A0_C
  A1["Autenticación fuerte e identidad criptográfica"]
  P --> A1
  A1_C["IA-02<br/>IA-04<br/>IA-05<br/>IA-07"]
  A1 --> A1_C
  A2["Protección de la transmisión"]
  P --> A2
  A2_C["SC-08<br/>SC-09<br/>SC-12<br/>SC-17"]
  A2 --> A2_C
  A3["Auditoría integral y no repudio"]
  P --> A3
  A3_C["AU-03<br/>AU-08<br/>AU-09<br/>AU-10<br/>AU-11"]
  A3 --> A3_C
  A4["Controles de sistemas externos y endpoints"]
  P --> A4
  A4_C["AC-20"]
  A4 --> A4_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-022/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
