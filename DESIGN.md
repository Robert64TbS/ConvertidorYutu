# DESIGN.md

Dirección visual y de experiencia de InsConverter. Todo cambio de interfaz debe respetarla.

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

La skin clásica usa una paleta por **roles**. Cada rol es una variable CSS (`--c-*`) con su valor claro y oscuro, definida en `src/style.css`, y Tailwind la expone como color: `bg-superficie`, `text-texto-suave`, `bg-primario`, etc. En los componentes no se escriben colores sueltos (`slate-600`, `indigo-700`…) ni pares `dark:`: el rol ya cambia solo con el tema.

| Rol (clase) | Claro | Oscuro | Uso |
|---|---|---|---|
| `fondo` | `#F8FAFC` | `#0B1020` | Fondo de página |
| `superficie` | `#FFFFFF` | `#151B2E` | Tarjetas, paneles, campos |
| `sutil` | `#F1F5F9` | `#1E2640` | Rellenos suaves (pestañas, etiquetas, hover) |
| `pista` | `#E2E8F0` | `#2A3350` | Barras de progreso vacías, esqueletos, botón apagado |
| `texto` | `#0F172A` | `#E6E9F2` | Texto principal |
| `texto-suave` | `#475569` | `#A3ACC2` | Texto secundario e íconos |
| `borde` / `borde-fuerte` | `#E2E8F0` / `#CBD5E1` | `#2A3350` / `#3B4668` | Bordes de tarjetas / de campos y botones |
| **`primario`** | `#4F46E5` | `#818CF8` | Botón principal, selección, progreso, foco |
| `sobre-primario` | `#FFFFFF` | `#0B1020` | Texto sobre el primario |
| `primario-suave` / `primario-texto` | `#EEF2FF` / `#4338CA` | `#1F2552` / `#A5B4FC` | Opción elegida, avisos de lista, enlaces |
| **`exito`** (teal) | `#0F766E` | `#2DD4BF` | "Listo", botón Descargar, pasos hechos |
| `sobre-exito` | `#FFFFFF` | `#0B1020` | Texto sobre el botón Descargar |
| `aviso` / `aviso-texto` sobre `aviso-suave` | `#F59E0B` / `#92400E` sobre `#FFFBEB` | `#FBBF24` / `#FCD34D` sobre `#2E2410` | Avisos (Mix, límite de la lista, duración) |
| `error` / `error-texto` sobre `error-suave` | `#DC2626` / `#B91C1C` sobre `#FEF2F2` | `#F87171` / `#FCA5A5` sobre `#331820` | Errores y campos inválidos |

- El primario se usa **solo** en el botón principal (Convertir), la opción seleccionada, la barra de progreso y el número del paso activo. **Descargar** va en teal, para que no compita con Convertir.
- En oscuro el primario y el teal son claros, así que el texto encima va oscuro (`#0B1020`), no blanco.
- El teal del botón en claro es `#0F766E`, no `#0D9488`: con `#0D9488` el texto blanco queda en 3,7:1 y no llega a AA.
- El ámbar `#F59E0B` no se usa como texto (no se lee sobre blanco); el texto de los avisos usa `aviso-texto`.
- Contraste WCAG AA comprobado en ambos temas: texto secundario 7,6:1 (claro) y 7,5:1 (oscuro) sobre la superficie; texto sobre el primario 6,3:1 y 6,4:1; texto sobre el teal 5,5:1 y 10,2:1. Foco de teclado siempre visible (`ring-2 ring-primario`).
- La skin retro tiene sus propios colores y no usa estos roles.

## Tema

Automático según el sistema, con un botón sol/luna en la cabecera. La elección se guarda en `localStorage` (`tema`). Se aplica con la clase `dark` en `<html>` antes de que cargue Vue, para evitar destellos.

## Distribución

- Cabecera: nombre de la herramienta, selector de skin y botón de tema.
- **Escritorio** (`lg:`, 1024 px o más), dos columnas: a la izquierda **lo que se elige** y a la derecha **lo que se confirma**.
  - Arriba: **Paso 1** (enlace o archivo) a la izquierda y la **vista previa** del video a la derecha.
  - Abajo: **Paso 2** a la izquierda y **Paso 3** a la derecha. El paso 3 se queda fijo a la vista mientras se baja por las opciones, con un resumen de lo elegido ("MP3 · Alta (192 kbps) · Video completo") justo encima de **Convertir**.
  - Con una **lista de reproducción**, la lista ocupa el lugar de la vista previa pero a la izquierda (necesita ancho) y el paso 3 ocupa toda la columna derecha.
- **Celular y tablet**: una sola columna en el orden de los pasos: paso 1, vista previa (o lista), paso 2 y paso 3.
- Al final, a todo el ancho, **Tus conversiones recientes**. Pie: aviso de uso responsable.

### Espaciado

- Cada paso es una tarjeta con `p-5` en el celular y `p-7` desde `sm:`; entre tarjetas, `gap-6` (`gap-8` entre columnas).
- Dentro del paso 2, cada grupo (formato y calidad, parte del video, ajustes opcionales) va separado por una línea y `py-6`. Dentro de un grupo, `gap-3` entre opciones. Junto = relacionado; separado = otro tema.
- Las opciones deciden sus columnas por el **ancho de su contenedor** (container queries), no por el de la pantalla: los formatos van uno por fila en espacios angostos y uno al lado del otro cuando caben; las calidades se reparten solas (`auto-fit`, mínimo 9,5 rem).
- Cada ajuste opcional (interruptor) va en su propio recuadro con borde, en dos columnas cuando hay espacio.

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
- Con "Una parte" aparece el **reproductor**: el video (en la clásica, debajo de los campos Desde y Hasta; en la retro, debajo de la lista), una barra con dos agarraderas (inicio y final) y cuatro botones secundarios: **Reproducir/Pausar**, **Escuchar mi parte**, **Empezar aquí** y **Terminar aquí**. El único botón con acento sigue siendo Convertir. Si el video no se puede ver fuera de YouTube, se muestra un aviso que dice que se usen los campos Desde y Hasta.

## Paso 1: enlace o archivo

- Pestañas **Pega un enlace** / **Sube tu archivo**. El archivo puede ser audio o video (MP3, M4A, WAV, FLAC, OGG, MP4, MOV, MKV, WebM), con el máximo en MB visible. Se puede arrastrar y soltar.
- Junto al campo del enlace, botón **Pegar** (lee el portapapeles; si el navegador no deja, dice cómo pegar a mano).
- Sin enlace, la vista previa ofrece **Probar con un video de ejemplo** (Big Buck Bunny, licencia CC BY).
- La vista previa muestra la duración sobre la miniatura y la insignia **CC** si el video tiene licencia Creative Commons.

## Listas de reproducción

- Un enlace de lista (`playlist?list=…`) muestra la lista en lugar de la vista previa: título, canal, el contador **12 de 25 seleccionados**, **Seleccionar todos / Quitar todos** y una fila por video (casilla, número, miniatura, título y duración). Todo lo que se puede convertir viene marcado, hasta el tope por lista.
- Se muestran todos los videos de la lista (hasta `MAX_PLAYLIST_LISTING`, 200), pero se convierten como máximo `MAX_PLAYLIST_ITEMS` (25) a la vez. Si la lista tiene más, vienen marcados los primeros 25, un aviso lo explica y el botón dice **Seleccionar los primeros 25**. Con el tope lleno, marcar otro no hace nada y avisa "Ya marcaste 25… Quita uno para marcar otro"; los que quedan sin marcar se ven en gris suave.
- Los videos privados, borrados o más largos que el máximo se ven apagados, sin casilla y con el motivo ("No disponible", "Dura más de 60 min").
- Un enlace de **un video que está en una lista** convierte ese video y ofrece, en un aviso como el del `?t=`, **Ver la lista**. Desde la lista se puede volver con **Solo el video del enlace**. Los Mix automáticos de YouTube (`list=RD…`) no se ofrecen: se convierte solo el video y un aviso en las dos skins explica que los Mix cambian cada vez y no se pueden bajar como lista.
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
- El título de la pestaña muestra el avance ("42 % · InsConverter", "Listo · …"). Al recargar se retoma la conversión.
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

- **Ventanas** metálicas con relieve, sombra y barra de título azul con brillo arriba y líneas de agarre, en el orden de los pasos: *InsConverter* (pantalla + paso 1) → *Lista de opciones* (paso 2) → *Controles* (paso 3).
- **Distribución**: en escritorio, las ventanas donde se elige van a la izquierda y *Controles* a la derecha, fija a la vista al bajar (con los botones a todo el ancho). En el celular, una columna. *Tus conversiones* va abajo a todo el ancho.
- Dentro de una ventana, los temas se separan con una **línea grabada** (`retro-groove`: oscura arriba, clara abajo) y las columnas dependen del ancho de la ventana.
- En las listas de opciones el **detalle va debajo del nombre** (nunca al lado, para que no se amontone) y la fila elegida lleva el triángulo de "sonando".
- **Pantalla LCD** verde (`#3dff7a` sobre `#050a06`): duración o porcentaje en grande, formato y calidad, ecualizador que se mueve al convertir, mensaje que se desplaza si es largo y barra de progreso en segmentos. Los lectores de pantalla reciben el mismo mensaje sin animación.
- **Listas tipo playlist**: filas numeradas en texto verde; la fila elegida en azul `#2a5bd7` con texto blanco.
- **Botón principal** azul `#2a5bd7`; los demás, metálicos. Al terminar solo queda en azul **Descargar**.
- **Fuente LCD**: VT323 (`font-lcd`), incluida en el proyecto (`@fontsource/vt323`); solo se descarga si se elige la skin retro. Se usa a 20 px o más; las instrucciones largas van en la fuente del sistema para que se lean fácil.
- **Foco** amarillo `#ffd84a` en todos los controles (también en los botones metálicos). Las animaciones se apagan con `prefers-reduced-motion`.
- La skin retro no tiene modo claro/oscuro: siempre usa sus propios colores.

## Librerías de interfaz

- **Lucide** (`lucide-vue-next`) para íconos. En la skin clásica se usan a través de `AppIcon` (nombres en español).
- **Reka UI** para controles accesibles sin estilo propio (grupos de opciones, selector de skin): da el manejo con teclado y los roles ARIA; el aspecto lo pone cada skin.
- **VueUse** para utilidades (por ejemplo, guardar la skin en `localStorage`).
