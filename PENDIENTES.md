# Pendientes y revisiones

Marca con `[x]` lo terminado y anota la fecha. Lo nuevo va al final de su sección.

## Hecho

- [x] Estructura inicial: FastAPI + RQ + yt-dlp, Vue 3 + Vite + Tailwind, Docker Compose (2026-12-04)

## Por hacer (para la primera versión funcional)

### Puesta en marcha
- [ ] Levantar `docker compose up --build` y probar una conversión MP3 y una MP4 de punta a punta
- [ ] `npm install` en `frontend/` y verificar que `npm run build` pasa sin errores de tipos
- [ ] Correr `pytest` dentro del contenedor y confirmar que todo está en verde
- [ ] Inicializar Git y hacer el primer commit

### Backend
- [ ] Programar la limpieza de archivos (`app/worker/cleanup.py`) cada X minutos: rq-scheduler, un contenedor con cron o una tarea al arrancar el worker
- [ ] Rate limiting por IP en `POST /jobs` (por ejemplo con `slowapi`)
- [ ] Límite de trabajos simultáneos por IP
- [ ] Endpoint `GET /info?url=` que devuelva título, miniatura y duración antes de convertir
- [ ] Manejar mejor los errores comunes de yt-dlp (video privado, con restricción de edad, no disponible en la región) con mensajes claros
- [ ] Logging estructurado de trabajos (inicio, fin, duración, error)
- [ ] Tests de `tasks.convert` y de `/jobs/{id}/file` con yt-dlp simulado (mock)

### Frontend
- [ ] Mostrar miniatura, título y duración del video antes de convertir
- [ ] Validar el enlace en el cliente antes de enviarlo
- [ ] Estado vacío y estados de error más claros (red caída, trabajo expirado)
- [ ] Botón "Convertir otro" que limpie el formulario al terminar
- [ ] Revisar diseño responsive en móvil
- [ ] Revisión de accesibilidad (foco, contraste, lectores de pantalla)

### Documentación
- [ ] Aviso legal visible en la interfaz (uso solo con contenido propio o con permiso)

## Mejoras a futuro

### Funcionalidad
- [ ] Elegir calidad: bitrate de MP3 (128/192/320) y resolución de MP4 (360p–1080p)
- [ ] Recortar un fragmento (inicio/fin) antes de convertir
- [ ] Otros formatos de audio (M4A, OPUS, WAV) y video (WEBM)
- [ ] Metadatos ID3 en el MP3: título, artista y portada
- [ ] Descarga de playlists completas en un ZIP (con límite de videos)
- [ ] Historial local de conversiones (localStorage)
- [ ] Cola múltiple: pegar varios enlaces a la vez

### Experiencia
- [ ] Progreso en tiempo real con SSE en lugar de polling
- [ ] Mostrar también el progreso de la conversión de FFmpeg, no solo el de la descarga
- [ ] Modo oscuro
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
