# Red Nacional del Perú (RNP) — Diseño técnico

Sitio web interactivo del Trabajo Final de **Redes y Comunicaciones 2** (UPC EPE, 2026). Muestra el diseño de la Red Nacional del Perú según el Anexo N.° 1: topología física y lógica, anillos, agregación, distribución, direccionamiento, alta disponibilidad, simulador de fallas y laboratorio GNS3.

**Integrantes:** Carlos Jesús Pinazo Macedo (U202322649) · Daniel Aldo Quesquén Farroñay (U202222416) · Ray Alexis Lescano Torres (U201513878)

**Página publicada:** `https://<tu-usuario>.github.io/<nombre-del-repositorio>/` (se activa en *Settings → Pages*).

## Qué contiene la página

| Vista | Contenido |
| --- | --- |
| Inicio | Base técnica A–E (Red, Diseño, Tipos de equipo, Ciudades, H.A.) y cumplimiento del Anexo |
| Mapa físico | Cada enlace core dibujado por su ruta real de fibra; anillos resaltables; agregación y 180 distribuciones |
| Lógica (pizarra) | Topología en formato pizarra, enlace lógico ↔ ruta física y tramos compartidos (SRLG) calculados |
| Ciudades y anillos | 10 nodos core, justificación, saltos a Lima y 6 anillos |
| Agregación | 22 capitales (Cuadro N.° 2) con 2 routers y 2 subidas a 2 core |
| Distribución | Las 180 capitales de provincia oficiales (Cuadro N.° 3) con buscador |
| Direccionamiento | Reglas de subneteo y calculadora por departamento (código INEI) |
| Simulador de fallas | Corta tramos de fibra o apaga nodos y mira qué queda conectado, la salida a Internet y la latencia |
| Equipos y H.A. | Huawei por capa, redundancia por capas y problemas geográficos/sociales |
| GNS3 | Cómo abrir el laboratorio, pruebas y direcciones de los 16 routers |
| Versiones | Cambios v1 → v2 → v3 y errores corregidos |
| Descargas | Informe Word, PPT, proyecto GNS3 y datos |

Para abrir una vista directamente agrega su nombre al enlace: `#fallas`, `#logica`, `#distribucion`, etc.

## Estructura del repositorio

```
index.html            Página completa (HTML + CSS + JS + datos embebidos, sin dependencias externas)
assets/img/           Figuras: topología física, pizarra, anillos, HLD, LLD y H.A.
descargas/            Informe .docx, presentación .pptx, proyecto GNS3 (.gns3project y .zip) y comandos
data/                 Datos abiertos del diseño: rnp.json y CSV (core, enlaces, agregación, distribución)
scripts/              Generadores en Python (datos, GNS3, figuras y sitio) para reproducir todo
```

## Cómo publicarlo con GitHub Pages

1. En GitHub Desktop: *File → Add local repository* → elegir esta carpeta → *Create a repository* → *Publish repository* (desmarcar *Keep this code private*).
2. En github.com, dentro del repositorio: *Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main` / `/ (root)` → Save*.
3. En uno o dos minutos la página queda en `https://<tu-usuario>.github.io/<nombre-del-repositorio>/`.

## Notas

- En el laboratorio GNS3 los equipos son **Cisco 7200 solo para la práctica**; el diseño real usa **Huawei** (NetEngine 8000, ATN 910D, OSN 9800, USG6700F, iMaster NCE-IP).
- La topología lógica, el mapa físico y el laboratorio salen de los mismos datos (`scripts/rnp_data.py`), por eso coinciden.
- Distancias y latencias son estimaciones por carretera (5 µs/km); deben confirmarse con el trazado real de la fibra.
- Límites departamentales y capitales de provincia: INEI/IDEP vía [juaneladio/peru-geojson](https://github.com/juaneladio/peru-geojson) (MPL-2.0).
- Prefijos públicos y AS: rangos de documentación (RFC 5737, RFC 3849, RFC 5398).
- Elaboración propia con asistencia de IA generativa; el contenido técnico debe validarse con el docente.
