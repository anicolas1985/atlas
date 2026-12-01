# SP-022 · Seguridad del directorio

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 17

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  DI["Director con dispositivo gestionado"] --> AF["Autenticación fuerte"]
  AF --> CA["Canal dedicado de distribución"]
  CA --> LC["Lectura controlada sin descarga"]
  LC --> RG["Registro de accesos"]
  RG --> AU["Revisión periódica"]
```

## Arquitectura

Canal dedicado para el material del directorio, con identidad fuerte por director, acceso registrado y dispositivos gestionados. La frontera es el canal de distribución; el correo habitual queda fuera.

### Componentes

- Canal aprobado con lectura controlada y sin descarga cuando el material lo exige.
- Autenticación fuerte por director, sin secretos compartidos.
- Dispositivos gestionados o flujo de lectura que no deje copias en el equipo.
- Registro de accesos y de cambios de dispositivo.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Canal dedicado distinto del correo | El correo habitual multiplica copias y reenvíos sin control. |
| Lectura sin descarga para material sensible | Reduce la superficie cuando el dispositivo del director no está gestionado. |
| Autenticación fuerte por director, sin secretos compartidos | Las contraseñas compartidas o reutilizadas son el punto de entrada más probable. |

### Alternativas evaluadas

#### Correo cifrado con adjuntos · descartada

**Pros:** Familiar para los directores.; Sin costo adicional..

**Contras:** Cada reenvío crea una copia fuera de control.; No permite revocar el acceso..

**Motivo:** No controla copias ni permite revocación.

#### Carpeta compartida con permisos · descartada

**Pros:** Barata y conocida..

**Contras:** Permite descarga y sincronización.; Sin registro de lectura detallado..

**Motivo:** Permite copiar el material sin dejar rastro útil.

#### Plataforma dedicada de directorio · evaluada

**Pros:** Controles nativos de lectura y revocación.; Registro de accesos..

**Contras:** Costo y período de adopción.; Requiere que los directores la usen..

**Motivo:** Opción válida si el volumen de materiales lo justifica.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Elegir la plataforma de distribución y configurar lectura controlada.
2. Forzar autenticación fuerte para todos los directores.
3. Definir qué dispositivos se permiten y cómo se gestionan.
4. Activar registro y revisar accesos cada trimestre.

## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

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
