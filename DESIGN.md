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
- Parte del video: **Todo el video (por defecto)** · Solo una parte, con campos **Desde** y **Hasta** en minutos:segundos (se acepta `1:30`, `1.30` o `90`). Si el video supera el máximo, ya viene marcada "Solo una parte" con el máximo permitido.
- Con "Solo una parte" aparece el **reproductor**: el video (en la clásica, en lugar de la miniatura; en la retro, debajo de la lista), una barra con dos agarraderas (inicio y final) y cuatro botones secundarios: **Reproducir/Pausar**, **Escuchar mi parte**, **Empezar aquí** y **Terminar aquí**. El único botón con acento sigue siendo Convertir. Si el video no se puede ver fuera de YouTube, se muestra un aviso que dice que se usen los campos Desde y Hasta.

## Skins

Hay dos apariencias. Se eligen con el selector **Clásico / Retro** de la cabecera y la elección se guarda en `localStorage` (`skin`). Al cambiar de skin no se pierde nada: las dos leen el mismo estado (`useConverter`).

- **Clásico** (predeterminada): todo lo descrito arriba. Es la pensada para cualquier persona.
- **Retro** (opcional): inspirada en los reproductores de escritorio de los 2000. Es un diseño **original**: no usa nombres, logos ni diseños de reproductores reales.

### Skin retro

Mantiene las mismas reglas de uso (pasos numerados con instrucción visible, opción recomendada marcada, botones con texto, controles de 48 px o más, errores que dicen qué hacer). Solo cambia la estética.

- **Ventanas** metálicas con relieve y barra de título con líneas de agarre, en el orden de los pasos: *Convertidor* (pantalla + paso 1) → *Lista de opciones* (paso 2) → *Controles* (paso 3).
- **Pantalla LCD** verde (`#3dff7a` sobre `#050a06`): duración o porcentaje en grande, formato y calidad, ecualizador que se mueve al convertir, mensaje que se desplaza si es largo y barra de progreso en segmentos. Los lectores de pantalla reciben el mismo mensaje sin animación.
- **Listas tipo playlist**: filas numeradas en texto verde; la fila elegida en azul `#2a5bd7` con texto blanco.
- **Botón principal** azul `#2a5bd7`; los demás, metálicos. Al terminar solo queda en azul **Descargar**.
- **Fuente LCD**: VT323 (`font-lcd`), incluida en el proyecto (`@fontsource/vt323`); solo se descarga si se elige la skin retro. Se usa a 20 px o más; las instrucciones largas van en la fuente del sistema para que se lean fácil.
- **Foco** amarillo `#ffd84a`. Las animaciones se apagan con `prefers-reduced-motion`.
- La skin retro no tiene modo claro/oscuro: siempre usa sus propios colores.

## Librerías de interfaz

- **Lucide** (`lucide-vue-next`) para íconos. En la skin clásica se usan a través de `AppIcon` (nombres en español).
- **Reka UI** para controles accesibles sin estilo propio (grupos de opciones, selector de skin): da el manejo con teclado y los roles ARIA; el aspecto lo pone cada skin.
- **VueUse** para utilidades (por ejemplo, guardar la skin en `localStorage`).
