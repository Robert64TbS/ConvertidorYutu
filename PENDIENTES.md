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

## Por hacer (para la primera versión funcional)

### Puesta en marcha
- [ ] Probar una conversión MP3 y una MP4 de punta a punta. **Bloqueado en la red de la oficina**: un firewall Fortinet intercepta el HTTPS de YouTube con un certificado en el que ni Windows confía (`CERTIFICATE_VERIFY_FAILED`). Probar en otra red o pedir a TI el certificado CA oficial. No desactivar la verificación SSL.
- [ ] Probar el Bloque 1 con YouTube real (fuera de la red de la oficina): vista previa, cada calidad, portada y etiquetas en el MP3, progreso de MP4 (video + audio) y mensajes de error reales
- [ ] El texto "disponible por 30 minutos" está fijo en `ConversionPanel.vue`: tomarlo de `FILE_TTL_MINUTES` (por ejemplo, devolverlo en `/info`)
- [ ] Revisar el aviso de npm: el `postinstall` de esbuild no se ejecutó (`npm install-scripts approve esbuild`). El build funciona igual.

### Backend
- [ ] Logging estructurado de trabajos (inicio, fin, duración, error)
- [ ] Tests de `tasks.convert` y de `/jobs/{id}/file` con yt-dlp simulado (mock)

### Frontend
- [ ] Revisar diseño responsive en un celular real
- [ ] Revisión de accesibilidad completa con lector de pantalla (en las dos skins)
- [ ] Probar la skin retro con miniaturas y títulos reales de YouTube (solo se probó con datos simulados)

## Mejoras a futuro

### Funcionalidad
- [x] Recortar un fragmento (inicio/fin) antes de convertir (2026-12-10): opción "Todo el video" (por defecto) / "Solo una parte" con campos Desde/Hasta en minutos:segundos, en las dos skins. yt-dlp baja solo ese tramo (`download_ranges`); el MP4 se corta exacto (`force_keyframes_at_cuts`) y el MP3 recortado pide audio M4A, porque con WebM/Opus el inicio se ignoraba. El límite de duración se aplica al fragmento, así que un video largo se puede convertir por partes (si es demasiado largo, ya viene marcada "Solo una parte"). Probado con YouTube real: MP3 de 0:05 a 0:12 → 7,00 s; MP4 → 7,00 s. 61 pruebas en verde.
- [x] Reproductor para elegir la parte sin escribir tiempos (2026-12-10): al marcar "Solo una parte" aparece el video (IFrame API de YouTube con `youtube-nocookie.com`, cargada solo en ese momento), una barra con dos agarraderas (Slider de Reka UI, también con teclado) y los botones Reproducir/Pausar, Empezar aquí, Terminar aquí y Escuchar mi parte. Los campos Desde/Hasta se mantienen sincronizados. Si el video no permite verse fuera de YouTube, se muestra un aviso y quedan los campos. Lógica compartida en `useClipPlayer.ts`. Probado en las dos skins: parte marcada con los botones de 0:02 a 0:08 → MP3 de 6,00 s.
- [ ] Reproductor: en videos largos, una parte corta deja las dos agarraderas casi encimadas. Se podría agregar un "zoom" de la barra alrededor de la parte elegida.
- [ ] Recorte: si un video no tiene audio M4A, se usa WebM y el fragmento podría empezar en 0:00. Si pasa, cortar después de descargar con FFmpeg.
- [ ] Recorte: el porcentaje de descarga puede no mostrarse con recorte (FFmpeg no siempre informa el tamaño total); la etapa sí se muestra
- [ ] Otros formatos de audio (M4A, OPUS, WAV) y video (WEBM)
- [ ] Descarga de playlists completas en un ZIP (con límite de videos)
- [ ] Historial local de conversiones (localStorage)
- [ ] Cola múltiple: pegar varios enlaces a la vez

### Experiencia
- [ ] Progreso en tiempo real con SSE en lugar de polling
- [ ] Porcentaje real durante la conversión de FFmpeg (hoy solo se indica la etapa "Convirtiendo…")
- [ ] PWA o "compartir a la app" desde el móvil
- [ ] Internacionalización (español / inglés)

### Infraestructura y operación
- [ ] Dockerfile del frontend y servir el build con Nginx como proxy inverso de la API
- [ ] `docker-compose.prod.yml` sin `--reload` ni volúmenes de código
- [ ] CI (GitHub Actions): pytest, `npm run build` y build de imágenes
- [ ] Actualización automática de yt-dlp (imagen semanal o comprobación al arrancar)
- [ ] Caché: si el mismo video y formato se pidió hace poco, reutilizar el archivo
- [ ] Almacenamiento en S3/R2 con enlaces firmados en lugar de disco local
- [ ] Varios workers y métricas (RQ Dashboard, Prometheus)
- [ ] Monitoreo de errores (Sentry)
- [ ] Soporte de cookies o proxy para evitar bloqueos de IP en servidores en la nube

### Seguridad
- [ ] CAPTCHA o verificación anti-bots si se publica
- [ ] Cabeceras de seguridad (CSP, HSTS) en producción
- [ ] Límite de tamaño de archivo además de duración
