# Pendientes y revisiones

Marca con `[x]` lo terminado y anota la fecha. Lo nuevo va al final de su sección.

## Hecho

- [x] Estructura inicial: FastAPI + RQ + yt-dlp, Vue 3 + Vite + Tailwind, Docker Compose (2026-12-04)
- [x] Inicializar Git y hacer el primer commit (2026-12-04)
- [x] `docker compose up --build` levanta Redis, API y worker (2026-12-04)
- [x] `pytest` en verde: 9 pruebas (2026-12-04)
- [x] `npm install` y `npm run build` sin errores de tipos (2026-12-04)
- [x] Fijar `opentelemetry-api<1.46`: con 1.46 la telemetría de FastAPI rompía todas las rutas con error 500 (2026-12-04)
- [x] **Bloque 1** (2026-12-04): dirección visual en `DESIGN.md`; `GET /info` con vista previa; calidad elegible (MP3 128/192/320 kbps, MP4 hasta lo que tenga el video, máx. 1080p); título, artista y portada en el MP3; progreso por etapas (descargando/convirtiendo); errores amables (privado, edad, miembros, país, no disponible, conexión, playlist, en vivo); interfaz en dos columnas con 3 pasos guiados, tema automático + botón, validación del enlace en el cliente y "Convertir otro video". 32 pruebas en verde.
- [x] Aviso de uso responsable visible en el pie de página (2026-12-04)
- [x] **Robustez básica** (2026-12-04): servicio `cleaner` que borra archivos vencidos cada 5 min; límites por IP (10 conversiones y 40 vistas previas cada 10 min, máx. 2 conversiones a la vez) con mensajes 429 en español y `Retry-After`; Redis y API publicados solo en `127.0.0.1`; Vite envía la IP real (`xfwd`); mensaje claro cuando un archivo ya expiró. 41 pruebas en verde.
- [x] **Skin retro opcional** (2026-12-04): selector Clásico/Retro que se recuerda; skin inspirada en reproductores de los 2000 (pantalla LCD con ecualizador y texto que se desplaza, listas tipo playlist, botones con relieve) con las mismas reglas de uso que la clásica; lógica compartida en `useConverter`; íconos con Lucide, controles accesibles con Reka UI, VueUse y fuente VT323 cargada solo con la skin retro.
- [x] **Paleta de colores** (2026-12-13): la skin clásica usa roles de color (`fondo`, `superficie`, `texto-suave`, `primario`, `exito`…) como variables CSS con valor claro y oscuro; modo oscuro azul noche con mejor contraste; Descargar y "Listo" en teal, avisos en ámbar; contraste AA revisado (ver DESIGN.md).

## Por hacer (para la primera versión funcional)

### Puesta en marcha
- [ ] Probar una conversión MP3 y una MP4 de punta a punta. **Bloqueado en la red de la oficina**: un firewall Fortinet intercepta el HTTPS de YouTube con un certificado en el que ni Windows confía (`CERTIFICATE_VERIFY_FAILED`). Probar en otra red o pedir a TI el certificado CA oficial. No desactivar la verificación SSL.
- [ ] Probar el Bloque 1 con YouTube real (fuera de la red de la oficina): vista previa, cada calidad, portada y etiquetas en el MP3, progreso de MP4 (video + audio) y mensajes de error reales
- [x] El texto "disponible por 30 minutos" ya no está fijo: `GET /jobs/{id}` devuelve `expires_at` y se muestra "Disponible hasta las …" (2026-12-13)
- [ ] Revisar el aviso de npm: el `postinstall` de esbuild no se ejecutó (`npm install-scripts approve esbuild`). El build funciona igual.

### Backend
- [x] Logging estructurado de trabajos en JSON (inicio, fin, error, reintento) (2026-12-13)
- [ ] Tests de `tasks.convert` y de `/jobs/{id}/file` con yt-dlp simulado (mock)

### Frontend
- [ ] Revisar diseño responsive en un celular real
- [ ] Revisión de accesibilidad completa con lector de pantalla (en las dos skins)
- [ ] Probar la skin retro con miniaturas y títulos reales de YouTube (solo se probó con datos simulados)

## Mejoras a futuro

### Funcionalidad
- [x] Recortar un fragmento (inicio/fin) antes de convertir (2026-12-10): opción "Todo el video" (por defecto) / "Solo una parte" con campos Desde/Hasta en minutos:segundos, en las dos skins. yt-dlp baja solo ese tramo (`download_ranges`); el MP4 se corta exacto (`force_keyframes_at_cuts`) y el MP3 recortado pide audio M4A, porque con WebM/Opus el inicio se ignoraba. El límite de duración se aplica al fragmento, así que un video largo se puede convertir por partes (si es demasiado largo, ya viene marcada "Solo una parte"). Probado con YouTube real: MP3 de 0:05 a 0:12 → 7,00 s; MP4 → 7,00 s. 61 pruebas en verde.
- [x] Reproductor para elegir la parte sin escribir tiempos (2026-12-10): al marcar "Solo una parte" aparece el video (IFrame API de YouTube con `youtube-nocookie.com`, cargada solo en ese momento), una barra con dos agarraderas (Slider de Reka UI, también con teclado) y los botones Reproducir/Pausar, Empezar aquí, Terminar aquí y Escuchar mi parte. Los campos Desde/Hasta se mantienen sincronizados. Si el video no permite verse fuera de YouTube, se muestra un aviso y quedan los campos. Lógica compartida en `useClipPlayer.ts`. Probado en las dos skins: parte marcada con los botones de 0:02 a 0:08 → MP3 de 6,00 s.
- [x] Reproductor: zoom de la barra alrededor de la parte elegida en videos de más de 2 minutos (2026-12-13)
- [ ] Recorte: si un video no tiene audio M4A, se usa WebM y el fragmento podría empezar en 0:00. Si pasa, cortar después de descargar con FFmpeg.
- [ ] Recorte: el porcentaje de descarga puede no mostrarse con recorte (FFmpeg no siempre informa el tamaño total); la etapa sí se muestra
- [x] Formato M4A sin volver a comprimir (2026-12-13). Siguen pendientes OPUS, WAV y WEBM.
- [x] Listas de reproducción (2026-12-13): se muestran todos los videos (hasta `MAX_PLAYLIST_ITEMS`, 25 por defecto) con casillas y "Seleccionar todos"; un trabajo por video en la cola `lotes` con progreso por video, descarga de cada uno y ZIP con todos. En las dos skins.
- [x] Historial local de conversiones (localStorage, hasta 10) (2026-12-13)
- [ ] Cola múltiple: pegar varios enlaces a la vez

### Experiencia
- [ ] Progreso en tiempo real con SSE en lugar de polling
- [ ] Porcentaje real durante la conversión de FFmpeg: ya existe para archivos subidos (`-progress`); con enlaces de YouTube sigue solo la etapa, con barra en movimiento
- [ ] PWA o "compartir a la app" desde el móvil
- [ ] Internacionalización (español / inglés)

### Infraestructura y operación
- [ ] Dockerfile del frontend y servir el build con Nginx como proxy inverso de la API
- [ ] `docker-compose.prod.yml` sin `--reload` ni volúmenes de código
- [ ] CI (GitHub Actions): pytest, `npm test`, `npm run build` y build de imágenes

### Mejoras del documento de ideas (2026-12-13, rama `feat/mejoras-analisis-y-diseno`)
- [x] Backend: enlaces limpios (sin listas, tiempos ni rastreo), M4A, título y artista editables, "Solo la canción" con SponsorBlock (solo si el video tiene marcas), volumen parejo y fundido (MP3), ZIP por capítulo, capítulos y licencia en `/info`, reintento automático ante fallas de red, caché de vista previa y de archivos, límite de tamaño, subida de archivos propios con FFmpeg, ventana deslizante en los límites y agrupación IPv6 /64, `/limits`, `/health` con estado del worker, errores de validación en español, logs JSON.
- [x] Docker Compose: healthchecks, `restart: unless-stopped`, contraseña opcional de Redis, `FORWARDED_ALLOW_IPS` configurable.
- [x] Frontend (las dos skins): nuevo diseño del prototipo, botón Pegar, video de ejemplo, oferta del `?t=`, capítulos, extras, progreso con etapa y título de la pestaña, retomar al recargar, reintentos con aviso de conexión, vista previa del resultado, historial, preferencias recordadas, barra fija en el celular, zoom del recorte.
- [x] Pruebas: `tests/test_mejoras.py` (backend) y Vitest para `src/utils` (frontend).
- [x] `pytest` (104 pruebas), `npm test` (36) y `npm run build` en verde (2026-12-13)
- [x] Listas de reproducción: `tests/test_playlists.py` y `utils/__tests__/playlist.test.ts`; `pytest` (134), `npm test` (50) y `npm run build` en verde (2026-12-13)
- [x] **Nueva distribución y UX/UI** (2026-12-13): clásica en dos columnas en escritorio (elegir a la izquierda, confirmar a la derecha con el paso 3 fijo y un resumen de lo elegido), grupos del paso 2 separados, opciones que se reparten según el ancho de su contenedor, ajustes en recuadros propios, reproductor del recorte junto a los campos. Retro: misma distribución con *Controles* fijo, barra de título con brillo, separadores grabados, detalle de cada opción debajo del nombre y foco amarillo en todo. Revisado con Impeccable (`npx impeccable detect`: 0 hallazgos). `pytest` (134), `npm test` (56) y `npm run build` en verde.
- [ ] Revisar la nueva distribución en el navegador (las dos skins, escritorio, tablet y celular): no se pudo ver renderizada en el entorno donde se hizo
- [x] **Listas de más de 25 videos** (2026-12-13): se muestran todos (hasta `MAX_PLAYLIST_LISTING`, 200) y se marcan hasta `MAX_PLAYLIST_ITEMS` (25) a la vez, con contador "12 de 25 seleccionados", "Seleccionar los primeros 25" y aviso al llegar al tope. Antes solo salían los primeros 25 y el aviso. Los Mix siguen sin ofrecerse.
- [x] **Aviso de Mix** (2026-12-13): un enlace de video con `list=RD…` convierte solo el video y avisa por qué, en las dos skins. Decisión: no se aceptan los Mix como lista.
- [x] **Listas sin videos** (2026-12-13): la lista salía con título y canal pero "0 videos". Causa: `sanitize_info(remove_private_keys=True)` de yt-dlp borra `entries`. Ahora se guarda una copia chica de la lista con sus videos, la caché usa clave nueva (`playlist:v2:`) y una lista sin videos muestra un error claro. Las pruebas usan el `sanitize_info` real de yt-dlp para no volver a esconderlo.
- [x] **Videos de hasta 60 min** (2026-12-13): `MAX_DURATION_SECONDS=3600`; para que alcance un MP4 de 1 h en 1080p, `JOB_TIMEOUT_SECONDS=1800` y `MAX_FILESIZE_MB=1500`.
- [ ] Con videos de 1 h, una lista de 25 en MP4 puede ocupar decenas de GB (más el ZIP) y tarda porque hay un solo worker que convierte de uno en uno: revisar el disco del servidor o bajar `MAX_PLAYLIST_ITEMS` para MP4
- [x] **README para portafolio** (2026-12-13): qué hace, stack, inicio rápido y aviso de uso personal.
- [ ] Poner en GitHub la descripción y los temas del repo (fastapi, vue, yt-dlp, ffmpeg, redis, rq, tailwindcss, typescript, docker-compose): se hace a mano en la página del repo
- [x] Capturas de las dos skins en el README (2026-12-13): `docs/capturas/clasica.png` y `retro.png`, a 1280 px de ancho y doble resolución, con el video de ejemplo cargado y el paso 2 a la vista
- [ ] Grabar `docs/capturas/demo.gif` (ver `docs/capturas/LEEME.md`) y quitar el comentario que lo oculta en el README
- [ ] Decidir licencia (por ejemplo MIT) y si el repo se renombra
- [x] **Nombre InsConverter** (2026-12-13): título de la pestaña, encabezados de las dos skins, API, README, DESIGN.md y CLAUDE.md. Siguen igual el nombre del repo, los servicios de Docker, las colas de RQ y las rutas de la API. README con insignias y diagrama; las capturas quedan comentadas hasta que existan.
- [ ] Probar con una lista real de más de 25 videos en las dos skins
- [ ] Probar una lista real: que `extract_flat` traiga la duración de cada video (si no, la fila sale sin duración y el límite se revisa al convertir) y cómo se ven los videos privados
- [ ] Listas: el ZIP vuelve a copiar los archivos, así que una lista larga en MP4 ocupa el doble de disco mientras no venza
- [ ] Probar en el navegador con YouTube real, en las dos skins y en un celular
- [x] `package-lock.json` incluye Vitest (2026-12-13). Se generó con npm 10, que no escribe el campo `libc`; npm 11 lo vuelve a poner al instalar.
- [ ] Revisar con la persona: el enlace del video de ejemplo (`aqz-KE-bpKQ`) y que el healthcheck de la API marque "no saludable" cuando no hay worker.
- Decisiones: se quitó 320 kbps (YouTube guarda el audio a ~160 kbps); el `?t=` del enlace se ofrece y no se aplica solo; "Solo la canción" y "Un archivo por capítulo" solo con el video completo; el fundido solo con una parte elegida.
- [ ] Actualización automática de yt-dlp (imagen semanal o comprobación al arrancar)
- [x] Caché: el mismo video con las mismas opciones reutiliza el archivo mientras no venza; la vista previa se guarda 10 min en Redis (2026-12-13)
- [ ] Almacenamiento en S3/R2 con enlaces firmados en lugar de disco local
- [ ] Varios workers y métricas (RQ Dashboard, Prometheus)
- [ ] Monitoreo de errores (Sentry)
- [ ] Soporte de cookies o proxy para evitar bloqueos de IP en servidores en la nube

### Seguridad
- [ ] CAPTCHA o verificación anti-bots si se publica
- [ ] Cabeceras de seguridad (CSP, HSTS) en producción
- [x] Límite de tamaño de archivo además de duración (`MAX_FILESIZE_MB`, `MAX_UPLOAD_MB`) (2026-12-13)
