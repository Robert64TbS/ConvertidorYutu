# CLAUDE.md

Guía para trabajar en este repositorio. Responde y documenta en **español**.

## Qué es

Web que convierte un enlace de YouTube a MP3 o MP4. El usuario pega el link, elige formato, ve el progreso y descarga el archivo.

## Stack

- **backend/**: FastAPI (Python 3.12), yt-dlp, FFmpeg, RQ + Redis.
- **frontend/**: Vue 3 + Vite + TypeScript + Tailwind CSS 4 (sin Pinia por ahora).
- **docker-compose.yml**: `redis`, `api`, `worker` y `cleaner` (borra archivos vencidos cada `CLEANUP_INTERVAL_MINUTES`). El frontend corre fuera de Docker con `npm run dev`.

## Estructura

```
backend/
  app/
    main.py              # App FastAPI, CORS, /health
    config.py            # Settings (pydantic-settings, lee .env)
    schemas.py           # Modelos Pydantic de entrada/salida
    queue.py             # Conexión Redis y cola RQ
    api/info.py          # GET /info?url= (vista previa: título, canal, duración, calidades)
    api/jobs.py          # POST /jobs, GET /jobs/{id}, GET /jobs/{id}/file
    services/downloader.py  # Todo lo que toca yt-dlp vive aquí (incluye errores amables)
    services/quality.py  # Calidades disponibles y sus nombres en lenguaje simple
    services/limits.py   # Límites por IP en Redis (peticiones por ventana y trabajos en curso)
    worker/tasks.py      # Tarea `convert`: progreso por etapas en job.meta
    worker/cleanup.py    # Borrado de archivos vencidos
  tests/                 # yt-dlp y Redis se simulan (fakeredis): las pruebas no salen a internet
frontend/
  src/
    api/client.ts        # Única capa que llama a fetch
    api/info.ts, api/jobs.ts  # Tipos y funciones por endpoint
    composables/
      useConverter.ts    # Estado y lógica de los 3 pasos, compartidos por las dos skins (provide/inject)
      useSkin.ts         # Skin elegida: 'clasico' (predeterminada) o 'retro'
      useTheme, useVideoInfo (debounce + abort), useConversion (polling)
    views/               # ClassicView y RetroView (esta última se carga solo si se elige)
    components/          # Piezas de la skin clásica + SkinSwitch
    components/retro/    # Piezas de la skin retro (ventana, LCD, listas)
    utils/youtube.ts     # Validación del enlace y formato de duración
    App.vue              # Crea el estado compartido y muestra la vista de la skin elegida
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
- **Redis y la API solo escuchan en `127.0.0.1`.** No los publiques en `0.0.0.0`: Redis no tiene contraseña, y la API confía en `X-Forwarded-For` (`FORWARDED_ALLOW_IPS="*"`) porque solo Vite puede llegar a ella. Para compartir en la red se expone únicamente Vite (`npm run dev -- --host`).
- Endpoints que llaman a YouTube o encolan trabajo llevan `Depends(rate_limit(...))`. Usa `queue.get_redis()` (no `from app.queue import get_redis`) para que las pruebas puedan sustituirlo.
- **Interfaz**: sigue [DESIGN.md](DESIGN.md). Textos en español, de tú, en lenguaje simple; siempre una opción marcada por defecto; cada error dice qué hacer.
- **Dos skins, una lógica**: el comportamiento va en `useConverter.ts`; las vistas solo dibujan. Una función nueva debe funcionar en las dos skins. Íconos con Lucide, controles interactivos con Reka UI (dales `aria-label` si su contenido es decorativo).
- Configuración nueva → agrégala a `config.py` y a `backend/.env.example`.
- El worker no recarga el código solo: tras cambiar `tasks.py` o `services/`, `docker compose restart worker`.
- Antes de dar algo por terminado: `pytest` en verde y `npm run build` sin errores de tipos.

## Notas sobre YouTube

- YouTube cambia su sistema seguido. Si las descargas empiezan a fallar, lo primero es actualizar yt-dlp (`pip install -U "yt-dlp[default]"` y reconstruir la imagen).
- yt-dlp necesita un runtime JS (Deno, incluido en el Dockerfile) para resolver los desafíos de YouTube.
- Las IPs de servidores en la nube suelen recibir bloqueos; en local funciona mejor.

## Pendientes

Las tareas abiertas y las ideas a futuro están en [PENDIENTES.md](PENDIENTES.md). Al terminar una tarea, márcala ahí.
