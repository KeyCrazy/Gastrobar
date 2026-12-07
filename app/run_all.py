"""Pipeline Entrega 2: seed + ingesta + consultas + RAGAS."""
from pathlib import Path
import json

from app.seed import seed
from app.ingest import ingest
from app.queries import run_sql, run_vectoriales
from app.evaluate import evaluate

OUT = Path(__file__).resolve().parent.parent / "outputs"


def main():
    OUT.mkdir(exist_ok=True)
    seed()
    ingest()
    sql = run_sql()
    vec = run_vectoriales()
    ev = evaluate()
    (OUT / "resumen_entrega2.json").write_text(
        json.dumps(
            {
                "sql_keys": list(sql),
                "vectorial_keys": list(vec),
                "ragas_resumen": ev["resumen"],
                "chunks": ev["chunks"],
            },
            default=str,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print("Listo. Revisa outputs/")


if __name__ == "__main__":
    main()
