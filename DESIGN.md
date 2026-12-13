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
- Formatos (lista con ícono, uno por fila): **Solo audio (MP3)** · **Audio M4A** (insignia "Nuevo": misma calidad que YouTube, sin volver a comprimir; no tiene selector de calidad) · **Video (MP4)**.
- Calidades de audio: Normal (128 kbps) · **Alta (192 kbps, por defecto)**. No hay 320 kbps: YouTube guarda el audio a unos 160 kbps y subirlo no mejora el sonido, solo el peso.
- Se recuerdan el último formato y la calidad de cada uno (`localStorage`).
- Calidades de video: Ligera (360p) · Normal (480p) · **Alta (720p, por defecto)** · Máxima (1080p). Solo se muestran las que el video tiene.
- Parte del video (control segmentado): **Todo (por defecto)** · **Un capítulo** (solo si el video tiene más de un capítulo; lista con nombre y tiempos) · **Una parte**, con campos **Desde** y **Hasta** en minutos:segundos (se acepta `1:30`, `1.30` o `90`). Si el video supera el máximo, ya viene marcada "Una parte" con el máximo permitido. Si el enlace trae un momento de inicio (`?t=`), se **ofrece** convertir desde ahí ("Sí, desde 1:35" / "No, todo el video"); nunca se aplica solo.
- En videos de más de 2 minutos la barra del reproductor tiene **Acercar la barra**: muestra solo la parte elegida con 30 s de margen, para ajustar al segundo.
- Con "Una parte" aparece el **reproductor**: el video (en la clásica, en lugar de la miniatura; en la retro, debajo de la lista), una barra con dos agarraderas (inicio y final) y cuatro botones secundarios: **Reproducir/Pausar**, **Escuchar mi parte**, **Empezar aquí** y **Terminar aquí**. El único botón con acento sigue siendo Convertir. Si el video no se puede ver fuera de YouTube, se muestra un aviso que dice que se usen los campos Desde y Hasta.

## Paso 1: enlace o archivo

- Pestañas **Pega un enlace** / **Sube tu archivo**. El archivo puede ser audio o video (MP3, M4A, WAV, FLAC, OGG, MP4, MOV, MKV, WebM), con el máximo en MB visible. Se puede arrastrar y soltar.
- Junto al campo del enlace, botón **Pegar** (lee el portapapeles; si el navegador no deja, dice cómo pegar a mano).
- Sin enlace, la vista previa ofrece **Probar con un video de ejemplo** (Big Buck Bunny, licencia CC BY).
- La vista previa muestra la duración sobre la miniatura y la insignia **CC** si el video tiene licencia Creative Commons.

## Listas de reproducción

- Un enlace de lista (`playlist?list=…`) muestra la lista en lugar de la vista previa: título, canal, cuántos videos están marcados, **Seleccionar todos / Quitar todos** y una fila por video (casilla, número, miniatura, título y duración). Todo lo que se puede convertir viene marcado.
- Los videos privados, borrados o más largos que el máximo se ven apagados, sin casilla y con el motivo ("No disponible", "Dura más de 30 min").
- Un enlace de **un video que está en una lista** convierte ese video y ofrece, en un aviso como el del `?t=`, **Ver la lista**. Desde la lista se puede volver con **Solo el video del enlace**. Los Mix automáticos de YouTube no se ofrecen.
- Formato y calidad se eligen una vez para todos; el recorte, el nombre de la canción y "Solo la canción" no aparecen. El botón dice cuántos: **Convertir 8 videos**.
- Paso 3: avance total ("Convirtiendo 3 de 8…") y una fila por video con su estado y porcentaje, y **Descargar** apenas cada uno termina. Al final, con dos o más listos, el botón de acento es **Descargar todo en un ZIP** (en el celular, en la barra fija). Los videos que fallan muestran su error en la fila, sin frenar a los demás.
- Retro: la lista va en su propia ventana, con filas tipo playlist; la fila marcada en azul `#2a5bd7` y una luz verde encendida.

## Opciones extra (paso 2)

Aparecen solo cuando aplican, debajo del formato y la parte:

- **Nombre de la canción** (audio): Título y Artista, ya propuestos a partir del título del video ("Artista - Canción (Official Video)" → Artista / Canción). Se guardan en el archivo y en su nombre.
- **Solo la canción** (audio, video completo): quita intros, patrocinios y charlas sin música usando las marcas de la comunidad (SponsorBlock). **Solo se muestra si el video tiene esas marcas**; si no, no aparece.
- **Volumen parejo** (MP3): normaliza el volumen.
- **Entrada y salida suaves** (MP3 con una parte elegida): 1 s de fundido al inicio y al final.
- **Un archivo por capítulo** (audio, video completo con capítulos): entrega un ZIP.

Los interruptores usan `AppSwitch` (Reka UI Switch) en la clásica y `RetroSwitch` (botón hundido con luz verde) en la retro. Ninguno usa el color de acento.

## Paso 3 y resultado

- Progreso con el texto de la etapa (Preparando, Descargando, Convirtiendo, Subiendo tu archivo) y porcentaje cuando se conoce; si no, una barra con franjas en movimiento (`progress-indeterminate`, se detiene con `prefers-reduced-motion`). Solo el texto de la etapa se anuncia a lectores de pantalla.
- El título de la pestaña muestra el avance ("42 % · Convertidor YouTube", "Listo · …"). Al recargar se retoma la conversión.
- Si se pierde la conexión: aviso ámbar y botón **Intentar de nuevo** (los reintentos automáticos esperan 1,5 s, 3 s y 6 s).
- Resultado: **¡Tu archivo está listo!**, tarjeta con nombre, formato, calidad, duración y peso, reproductor para escucharlo o verlo antes de descargar (no con ZIP), **Descargar**, "Disponible hasta las …" (hora real de vencimiento) y **Convertir otro video**.
- **Tus conversiones recientes**: hasta 10, guardadas solo en este navegador, con **Descargar** mientras no venzan o **Convertir de nuevo** después.
- **Celular**: una barra fija abajo lleva la acción principal (Convertir, progreso o Descargar) y los botones del paso 3 se ocultan, para que siga habiendo un solo botón de acento visible. Al llegar la vista previa, la página baja sola al paso 2.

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
