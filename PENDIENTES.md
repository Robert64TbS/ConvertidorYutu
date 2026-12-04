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

## Por hacer (para la primera versión funcional)

### Puesta en marcha
- [ ] Probar una conversión MP3 y una MP4 de punta a punta. **Bloqueado en la red de la oficina**: un firewall Fortinet intercepta el HTTPS de YouTube con un certificado en el que ni Windows confía (`CERTIFICATE_VERIFY_FAILED`). Probar en otra red o pedir a TI el certificado CA oficial. No desactivar la verificación SSL.
- [ ] Probar el Bloque 1 con YouTube real (fuera de la red de la oficina): vista previa, cada calidad, portada y etiquetas en el MP3, progreso de MP4 (video + audio) y mensajes de error reales
- [ ] El texto "disponible por 30 minutos" está fijo en `ConversionPanel.vue`: tomarlo de `FILE_TTL_MINUTES` (por ejemplo, devolverlo en `/info`)
- [ ] Revisar el aviso de npm: el `postinstall` de esbuild no se ejecutó (`npm install-scripts approve esbuild`). El build funciona igual.

### Backend
- [ ] Programar la limpieza de archivos (`app/worker/cleanup.py`) cada X minutos: rq-scheduler, un contenedor con cron o una tarea al arrancar el worker
- [ ] Rate limiting por IP en `POST /jobs` (por ejemplo con `slowapi`)
- [ ] Límite de trabajos simultáneos por IP
- [ ] Logging estructurado de trabajos (inicio, fin, duración, error)
- [ ] Tests de `tasks.convert` y de `/jobs/{id}/file` con yt-dlp simulado (mock)

### Frontend
- [ ] Mensaje específico cuando el trabajo expiró (404 al consultar o descargar)
- [ ] Revisar diseño responsive en un celular real
- [ ] Revisión de accesibilidad completa con lector de pantalla

### Documentación
- [ ] Aviso legal visible en la interfaz (uso solo con contenido propio o con permiso)

## Mejoras a futuro

### Funcionalidad
- [ ] Recortar un fragmento (inicio/fin) antes de convertir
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
