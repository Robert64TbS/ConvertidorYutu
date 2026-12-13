# InsConverter

![Vue 3](https://img.shields.io/badge/Vue-3-42b883?logo=vuedotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178c6?logo=typescript&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python_3.12-009688?logo=fastapi&logoColor=white)
![Redis + RQ](https://img.shields.io/badge/Redis-RQ-dc382d?logo=redis&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ed?logo=docker&logoColor=white)
![Pruebas](https://img.shields.io/badge/pruebas-pytest_%2B_Vitest-6e9f18)

Convierte un enlace de YouTube, o un archivo propio, a MP3, M4A o MP4. Es una herramienta personal: cada quien la corre en su propia PC con Docker y no depende de ningún servidor externo.

<!--
Capturas: se muestran cuando existan estos archivos en docs/capturas/ (ver docs/capturas/LEEME.md).
Para activarlas, quita este comentario.

| Skin clásica | Skin retro |
|---|---|
| ![Skin clásica](docs/capturas/clasica.png) | ![Skin retro](docs/capturas/retro.png) |

![InsConverter convirtiendo una lista](docs/capturas/demo.gif)
-->

## Qué hace

- **Tres formatos:** MP3 (128 o 192 kbps), M4A con el audio original y MP4 hasta 1080p. Videos de hasta 60 minutos.
- **Solo la parte que quieres:** el video completo, un capítulo o un tramo marcado con un reproductor, con entrada y salida suaves opcionales.
- **Ajustes de audio:** volumen parejo, "Solo la canción" (quita las partes sin música de los videoclips con SponsorBlock) y un archivo por capítulo.
- **Etiquetas en el MP3:** título, artista y portada.
- **Listas de reproducción:** muestra todos los videos (hasta 200), eliges hasta 25 y se convierten en cola, cada uno con su avance. Al final, todo en un ZIP.
- **Archivos propios:** sube un audio o video de tu PC y conviértelo igual.
- **Dos skins:** una clásica, limpia y con tema claro u oscuro, y una retro inspirada en los reproductores de los 2000. Las dos usan la misma lógica.
- **Historial** de lo convertido, guardado en el navegador.
- **Pensado para no abusar:** límites por IP, archivos que se borran solos y caché para no consultar dos veces lo mismo a YouTube.

## Stack

| Capa | Tecnología |
|---|---|
| Frontend | Vue 3 + Vite + TypeScript + Tailwind CSS 4, Reka UI, VueUse, Lucide |
| API | FastAPI (Python 3.12) + pydantic |
| Descarga y conversión | yt-dlp + FFmpeg (+ Deno para los desafíos JS de YouTube) |
| Cola de trabajos | RQ + Redis (una cola para videos sueltos y otra para listas) |
| Pruebas | pytest + fakeredis, Vitest |
| Entorno | Docker Compose |

## Cómo funciona

```mermaid
flowchart LR
  UI["Vue 3<br/>(dos skins)"] -->|"/info, /jobs, /playlist"| API[FastAPI]
  API -->|encola| Q[("Redis + RQ<br/>colas conversions y lotes")]
  Q --> W["Worker<br/>yt-dlp + FFmpeg"]
  W -->|"archivo listo"| D[("downloads/")]
  UI -->|"consulta el avance<br/>y descarga"| API
```

La API nunca convierte: solo valida, encola y entrega. El worker baja con yt-dlp, convierte con FFmpeg y deja cada archivo en su propia carpeta, que el servicio `cleaner` borra cuando vence.

## Inicio rápido

Requisitos: Docker Desktop y Node.js 20+.

```powershell
docker compose up --build -d
cd frontend; npm install; npm run dev
```

Abre http://localhost:5173. La API queda en http://localhost:8000 (documentación en `/docs`).

## Paso a paso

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
cd frontend; npm run build           # revisa los tipos y arma la versión final
```

## Configuración opcional

- `REDIS_PASSWORD`: contraseña de Redis (Docker Compose la pasa a Redis y a `REDIS_URL`).
- `FORWARDED_ALLOW_IPS`: desde qué IPs se confía en `X-Forwarded-For` (por defecto `*`, solo para local).
- En `backend/.env`: `MAX_DURATION_SECONDS`, `MAX_FILESIZE_MB`, `MAX_UPLOAD_MB`, `INFO_CACHE_SECONDS`, `NETWORK_RETRY_SECONDS`, `SPONSORBLOCK_API`, `MAX_PLAYLIST_ITEMS`, `MAX_PLAYLIST_LISTING`, `RATE_LIMIT_BATCHES`. Ver `backend/.env.example`.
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

## Aviso de uso

Proyecto personal y de portafolio, para usar en tu propia PC. Los Términos de Servicio de YouTube no permiten descargar contenido fuera de sus propias funciones: usa esta herramienta solo con contenido propio, con licencia libre (por ejemplo Creative Commons) o con permiso del titular. No la publiques como servicio abierto.
