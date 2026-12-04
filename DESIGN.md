# DESIGN.md

Dirección visual y de experiencia del Convertidor YouTube. Todo cambio de interfaz debe respetarla.

## Para quién

Para cualquier persona, **incluidas las que usan poco la tecnología**. Si algo necesita explicación, se explica en pantalla, junto al paso, sin clics extra.

## Principios

1. **Una acción principal por zona.** Solo un botón con color de acento visible a la vez.
2. **Lenguaje simple primero, dato técnico después.** "Alta" con "720p" debajo, en pequeño.
3. **Siempre hay una opción marcada por defecto.** Nadie debería tener que elegir algo que no entiende.
4. **Cada error dice qué hacer.** "Este video es privado. Prueba con otro enlace." Nunca códigos ni texto en inglés.
5. **Nada depende de saber atajos.** Botones grandes, nada de doble clic ni gestos ocultos.

## Estilo

- **Minimalista y limpio**: mucho espacio, superficies planas, bordes suaves (`rounded-2xl` en tarjetas, `rounded-xl` en controles), sombras mínimas.
- **Tipografía**: fuente del sistema (`system-ui`), texto base de 17 px, títulos en `font-semibold`. Interlineado cómodo.
- **Tamaños táctiles**: controles de al menos 48 px de alto.

## Color

| Uso | Claro | Oscuro |
|---|---|---|
| Fondo de página | `slate-50` | `slate-950` |
| Superficie (tarjetas) | `white` | `slate-900` |
| Borde | `slate-200` | `slate-800` |
| Texto principal | `slate-900` | `slate-100` |
| Texto secundario | `slate-600` | `slate-400` |
| **Acento** (botón principal, selección, progreso) | `indigo-600` | `indigo-600` (botón) / `indigo-400` (texto y bordes) |
| Error | `red-700` sobre `red-50` | `red-300` sobre `red-950` |
| Éxito | `emerald-700` | `emerald-400` |

- El acento se usa **solo** en el botón principal, la opción seleccionada, la barra de progreso y el número del paso activo.
- El texto blanco va siempre sobre `indigo-600` o más oscuro (el contraste de `indigo-500` con blanco no llega a AA).
- Contraste mínimo WCAG AA en ambos temas. Foco de teclado siempre visible (`ring-2 ring-indigo-500`).

## Tema

Automático según el sistema, con un botón sol/luna en la cabecera. La elección se guarda en `localStorage` (`tema`). Se aplica con la clase `dark` en `<html>` antes de que cargue Vue, para evitar destellos.

## Distribución

- Cabecera: nombre de la herramienta y botón de tema.
- **Paso 1** a todo el ancho: campo del enlace.
- Debajo, **dos columnas** en escritorio (`md:` en adelante), apiladas en móvil:
  - **Izquierda**: vista previa del video (miniatura, título, canal, duración). Sin enlace, muestra un estado vacío amable.
  - **Derecha**: **Paso 2** (formato y calidad) y **Paso 3** (convertir, progreso y descarga).
- Pie: aviso de uso responsable.

## Textos

- **De tú, cercano**: "Pega tu enlace", "Tu archivo está listo".
- Pasos numerados con una instrucción corta siempre visible:
  1. **Pega tu enlace**: "Copia el enlace del video en YouTube y pégalo aquí."
  2. **Elige qué quieres**: "Solo el audio o el video completo. Ya dejamos marcada la opción recomendada."
  3. **Descarga**: "Toca Descargar y el archivo se guardará en tu carpeta de Descargas."
- Formatos: **Solo audio (MP3)** / **Video (MP4)**.
- Calidades de audio: Normal (128 kbps) · **Alta (192 kbps, por defecto)** · Máxima (320 kbps).
- Calidades de video: Ligera (360p) · Normal (480p) · **Alta (720p, por defecto)** · Máxima (1080p). Solo se muestran las que el video tiene.
