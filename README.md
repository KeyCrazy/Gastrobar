# Gastrobar — Entrega 2

Sistema híbrido relacional-vectorial (PostgreSQL + pgvector) con chunking ×3, CLIP, RAG (Groq) y métricas tipo RAGAS.

## Lo único que debes hacer tú

1. **Abre Docker Desktop** y espera a que diga **Engine running**.
2. (Opcional) Llave de Groq en `.env`: https://console.groq.com/keys  
   Sin llave igual corre la ingesta y las consultas; el LLM y RAGAS-judge quedan en modo reducido.
3. En PowerShell, **dentro de esta carpeta**:

```powershell
cd "C:\Users\user\OneDrive\Desktop\bases de datos\kk"
docker compose up -d --build
```

4. Abre **http://localhost:8890** (token: `bd-relacionales`).
5. En Jupyter: `notebooks/00_entrega2_pipeline.ipynb` → **Run All**.

La primera vez descarga modelos (~1.6 GB) y puede tardar **15–30 min**. Al terminar, `outputs/` tiene JSON y el script del informe arma el Word/PDF.

Puertos: Postgres **5434**, Jupyter **8890** (no chocan con el laboratorio 5433/8888).
