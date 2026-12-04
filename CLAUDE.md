# CLAUDE.md

Guía para trabajar en este repositorio. Responde y documenta en **español**.

## Qué es

Web que convierte un enlace de YouTube a MP3 o MP4. El usuario pega el link, elige formato, ve el progreso y descarga el archivo.

## Stack

- **backend/**: FastAPI (Python 3.12), yt-dlp, FFmpeg, RQ + Redis.
- **frontend/**: Vue 3 + Vite + TypeScript + Tailwind CSS 4 (sin Pinia por ahora).
- **docker-compose.yml**: `redis`, `api` y `worker`. El frontend corre fuera de Docker con `npm run dev`.

## Estructura

```
backend/
  app/
    main.py              # App FastAPI, CORS, /health
    config.py            # Settings (pydantic-settings, lee .env)
    schemas.py           # Modelos Pydantic de entrada/salida
    queue.py             # Conexión Redis y cola RQ
    api/jobs.py          # POST /jobs, GET /jobs/{id}, GET /jobs/{id}/file
    services/downloader.py  # Todo lo que toca yt-dlp vive aquí
    worker/tasks.py      # Tarea `convert` que ejecuta el worker
    worker/cleanup.py    # Borrado de archivos vencidos
  tests/
frontend/
  src/
    api/jobs.ts          # Cliente HTTP tipado (única capa que llama a fetch)
    components/          # ConverterForm, JobProgress
    App.vue              # Orquesta el formulario y el polling
```

## Comandos

```powershell
docker compose up --build          # API (8000), worker y Redis
docker compose run --rm api pytest # Pruebas del backend
cd frontend; npm install; npm run dev   # Frontend en 5173
cd frontend; npm run build         # Type-check + build
```

## Reglas del proyecto

- **El worker de RQ no funciona nativo en Windows** (usa `fork`). Corre backend y worker siempre en Docker.
- **yt-dlp solo se usa desde `services/downloader.py`.** Las rutas y las tareas no lo importan directamente.
- **Nunca construyas comandos de shell con la URL del usuario.** Se usa yt-dlp como librería; si alguna vez hace falta un subproceso, los argumentos van en lista, sin `shell=True`.
- **Valida el host** con `is_youtube_url` antes de encolar. No aceptes playlists (`noplaylist: True`).
- Cada trabajo escribe solo en `downloads/<job_id>/`. Al servir un archivo, comprueba que esté dentro de `DOWNLOADS_DIR`.
- Los mensajes de error que ve el usuario se guardan en `job.meta["error"]`, en español y sin detalles internos.
- El frontend llama a la API vía `/api/*` (proxy de Vite). No hardcodees `localhost:8000` en componentes.
- Configuración nueva → agrégala a `config.py` y a `backend/.env.example`.
- Antes de dar algo por terminado: `pytest` en verde y `npm run build` sin errores de tipos.

## Notas sobre YouTube

- YouTube cambia su sistema seguido. Si las descargas empiezan a fallar, lo primero es actualizar yt-dlp (`pip install -U "yt-dlp[default]"` y reconstruir la imagen).
- yt-dlp necesita un runtime JS (Deno, incluido en el Dockerfile) para resolver los desafíos de YouTube.
- Las IPs de servidores en la nube suelen recibir bloqueos; en local funciona mejor.

## Pendientes

Las tareas abiertas y las ideas a futuro están en [PENDIENTES.md](PENDIENTES.md). Al terminar una tarea, márcala ahí.
