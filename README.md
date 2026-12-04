# Convertidor YouTube

Convierte un enlace de YouTube a MP3 (audio) o MP4 (video).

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

## Pruebas del backend

```powershell
docker compose run --rm api pytest
```

## Flujo

1. `POST /jobs` con `{ url, format }` → crea un trabajo en la cola y responde `202`.
2. `GET /jobs/{id}` → estado (`queued`, `started`, `finished`, `failed`) y progreso.
3. `GET /jobs/{id}/file` → descarga el archivo cuando está listo.

## Aviso

Los Términos de Servicio de YouTube no permiten descargar contenido fuera de sus propias funciones. Usa esta herramienta solo con contenido propio, con licencia libre o con permiso del titular.
