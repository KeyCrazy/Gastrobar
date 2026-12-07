# Gastrobar — Entrega 2

Sistema híbrido relacional-vectorial (PostgreSQL + pgvector) con chunking ×3, CLIP, RAG (Groq) y métricas tipo RAGAS.

## Requisitos

* Git
* Docker Desktop (Engine running)

## Arranque rápido

1. (Opcional) Copia `.env.example` → `.env` y pon tu `GROQ_API_KEY` (https://console.groq.com/keys).
2. En PowerShell, dentro de esta carpeta:

```powershell
docker compose up -d
```

3. Abre **http://localhost:8890** (token: `bd-relacionales`).
4. En Jupyter: `notebooks/00_entrega2_pipeline.ipynb` → **Run All**.

La primera vez descarga modelos y puede tardar. Resultados en `outputs/` (local, no versionado).

## Puertos y conexión

| Servicio  | Puerto host |
|-----------|-------------|
| Postgres  | **5434**    |
| Jupyter   | **8890**    |

* Usuario BD: `estudiante`
* Password: ver `.env` / `.env.example`
* Base: `gastrobar`

## Estructura relevante

```text
.
├── app/                 # seed, ingest, queries, RAG, evaluate
├── notebooks/           # pipeline Entrega 2
├── data/imagenes/       # catálogo CLIP
├── schema.sql           # esquema completo
├── docker-compose.yml
├── sql/schema.sql       # schema histórico del remoto (si aplica)
└── README.md
```

## Comandos útiles

```powershell
docker compose stop
docker compose down -v
docker compose up -d
docker compose logs -f
```
