# Convertidor YouTube

Convierte un enlace de YouTube, o un archivo propio, a MP3, M4A (audio) o MP4 (video).

| Capa | Tecnología |
|---|---|
| Frontend | Vue 3 + Vite + TypeScript + Tailwind CSS 4 |
| API | FastAPI (Python 3.12) |
| Descarga y conversión | yt-dlp + FFmpeg (+ Deno para los desafíos JS de YouTube) |
| Cola de trabajos | RQ + Redis |
| Entorno | Docker Compose |

## Cómo levantarlo

Requisitos: Docker Desktop y Node.js 20+.

```powershell
docker compose up --build
```

Esto levanta Redis, la API en http://localhost:8000 (docs en `/docs`) y el worker.

En otra terminal:

```powershell
cd frontend
npm install
npm run dev
```

Abre http://localhost:5173.

## Pruebas

```powershell
docker compose run --rm api pytest   # backend
cd frontend; npm test                # frontend (Vitest)
```

## Configuración opcional

- `REDIS_PASSWORD`: contraseña de Redis (Docker Compose la pasa a Redis y a `REDIS_URL`).
- `FORWARDED_ALLOW_IPS`: desde qué IPs se confía en `X-Forwarded-For` (por defecto `*`, solo para local).
- En `backend/.env`: `MAX_FILESIZE_MB`, `MAX_UPLOAD_MB`, `INFO_CACHE_SECONDS`, `NETWORK_RETRY_SECONDS`, `SPONSORBLOCK_API`, `MAX_PLAYLIST_ITEMS`, `RATE_LIMIT_BATCHES`. Ver `backend/.env.example`.
- `GET /health` responde `degraded` si no hay ningún worker y 503 si Redis no responde.

## Flujo

1. `POST /jobs` con `{ url, format }` → crea un trabajo en la cola y responde `202`.
2. `GET /jobs/{id}` → estado (`queued`, `started`, `finished`, `failed`) y progreso.
3. `GET /jobs/{id}/file` → descarga el archivo cuando está listo (acepta descargas por partes, para escucharlo antes).

Además: `GET /info?url=` (vista previa con capítulos, licencia y si tiene marcas de partes sin música), `POST /uploads` (archivo propio, multipart) y `GET /limits` (máximos que muestra la interfaz).

Listas de reproducción:

1. `GET /playlist?url=` → los videos de la lista (título, duración, miniatura, si se pueden convertir), hasta `MAX_PLAYLIST_LISTING` (200 por defecto). Se pueden marcar y convertir hasta `MAX_PLAYLIST_ITEMS` (25) a la vez.
2. `POST /batches` con `{ list_id, video_ids, format, quality, normalize }` → un trabajo por video, en la cola `lotes`.
3. `GET /batches/{id}` → el avance de cada video; cada uno se descarga con `GET /jobs/{id}/file`.
4. `POST /batches/{id}/zip` → cuando todos terminaron, junta los archivos listos en un ZIP (se descarga igual, como un trabajo).

## Aviso

Los Términos de Servicio de YouTube no permiten descargar contenido fuera de sus propias funciones. Usa esta herramienta solo con contenido propio, con licencia libre o con permiso del titular.
