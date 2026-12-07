# Gastrobar — Entrega 2

PostgreSQL + pgvector · chunking ×3 · CLIP · RAG (Groq) · métricas tipo RAGAS

## Para el profesor (lo más corto)

1. Instalar / abrir **Docker Desktop** (Engine running).
2. En esta carpeta, doble clic en **`start.bat`**  
   o en PowerShell:

```powershell
.\start.ps1
```

3. Se abre el navegador en Jupyter. Abre  
   `notebooks/00_entrega2_pipeline.ipynb` → **Run → Run All Cells**.

Listo. No hace falta configurar nada más para ver el sistema.

| Dato | Valor |
|------|--------|
| URL | http://localhost:8890/lab?token=bd-relacionales |
| Token | `bd-relacionales` |
| Postgres | localhost:**5434** · user `estudiante` · pass `gastrobar.123` · db `gastrobar` |

### Demo sin abrir Jupyter (opcional)

Con los contenedores arriba:

```powershell
.\demo.ps1
```

Eso corre seed → ingesta → SQL/vectorial → evaluación y deja JSON en `outputs/`.

### LLM (opcional)

Sin llave Groq igual corren SQL, vectores e imágenes. Para respuestas LLM más completas, edita `.env` y pon `GROQ_API_KEY` (https://console.groq.com/keys). El script ya crea `.env` solo.

---

## Si ya clonaste el repo

```powershell
git clone https://github.com/KeyCrazy/Gastrobar.git
cd Gastrobar
.\start.ps1
```

## Parar / reiniciar

```powershell
docker compose stop
docker compose down -v
docker compose up -d --build
```

## Estructura

```text
app/          seed, ingest, queries, RAG, evaluate
notebooks/    pipeline Entrega 2
data/         imágenes CLIP
schema.sql    esquema completo
start.ps1     arranque 1 clic
demo.ps1      pipeline automático
```
