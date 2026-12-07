import json
from pathlib import Path

from sentence_transformers import SentenceTransformer

from app.db import get_conn

OUT = Path(__file__).resolve().parent.parent / "outputs"
TEXT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
CLIP_TXT = "sentence-transformers/clip-ViT-B-32-multilingual-v1"


SQL_CLASICAS = [
    (
        "productos_activos",
        "Productos activos y precio",
        "SELECT nombre, precio_venta, cantidad_disponible, estado FROM producto WHERE estado='activo' ORDER BY nombre",
    ),
    (
        "clientes_mayores",
        "Clientes con mayoría de edad",
        "SELECT nombres, apellidos, fecha_nacimiento, EXTRACT(YEAR FROM age(fecha_nacimiento)) AS edad FROM cliente",
    ),
    (
        "promos_vigentes",
        "Promociones vigentes hoy",
        "SELECT nombre, tipo_beneficio, fecha_inicio, fecha_fin FROM promocion WHERE CURRENT_DATE BETWEEN fecha_inicio AND fecha_fin",
    ),
    (
        "stock_bajo",
        "Ingredientes bajo stock mínimo",
        "SELECT nombre, cantidad_disponible, stock_minimo FROM ingrediente WHERE cantidad_disponible < stock_minimo OR cantidad_disponible < stock_minimo + 2",
    ),
    (
        "eventos_artistas",
        "Eventos con artistas",
        """SELECT e.nombre, e.fecha, a.nombre_artistico, ea.pago_acordado
           FROM evento e
           JOIN evento_artista ea ON e.id_evento=ea.id_evento
           JOIN artista a ON a.id_artista=ea.id_artista
           ORDER BY e.fecha""",
    ),
]


def run_sql():
    conn = get_conn()
    cur = conn.cursor()
    results = {}
    for key, title, sql in SQL_CLASICAS:
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
        results[key] = {"titulo": title, "sql": sql, "filas": rows}
        print(f"\n== {title} ({len(rows)} filas) ==")
        for r in rows[:8]:
            print(r)
    conn.close()
    OUT.mkdir(exist_ok=True)
    (OUT / "sql_clasicas.json").write_text(json.dumps(results, default=str, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


def _search_text(cur, query_vec, estrategia, k=5, hybrid_sql_extra="", params=()):
    sql = f"""
        SELECT e.id_embedding, e.chunk_id, e.estrategia_chunking, e.chunk_texto,
               d.titulo, 1 - (e.vector_embedding <=> %s::vector) AS score,
               d.id_doc
        FROM embeddings_texto e
        JOIN documentos d ON d.id_doc = e.id_doc
        {hybrid_sql_extra}
        WHERE e.estrategia_chunking = %s
        ORDER BY e.vector_embedding <=> %s::vector
        LIMIT %s
    """
    cur.execute(sql, (query_vec, *params, estrategia, query_vec, k))
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def run_vectoriales():
    text_model = SentenceTransformer(TEXT_MODEL, device="cpu")
    clip_text = SentenceTransformer(CLIP_TXT, device="cpu")
    conn = get_conn()
    cur = conn.cursor()

    q_text = "¿Cuál es el precio de la bandeja paisa y qué incluye?"
    vec = text_model.encode([q_text], convert_to_numpy=True, normalize_embeddings=True)[0].tolist()
    texto_texto = _search_text(cur, vec, "sentence-aware", k=5)

    q_clip = "cóctel canelazo sour de lulo y canela en copa"
    cvec = clip_text.encode([q_clip], convert_to_numpy=True, normalize_embeddings=True)[0].tolist()
    cur.execute(
        """
        SELECT i.id_img, i.descripcion, i.ruta_archivo,
               1 - (ei.vector_embedding <=> %s::vector) AS sim_img
        FROM embeddings_imagen ei
        JOIN imagenes i ON i.id_img = ei.id_img
        """,
        (cvec,),
    )
    texto_imagen = []
    import numpy as np

    qn = np.asarray(cvec, dtype=float)
    qn = qn / (np.linalg.norm(qn) + 1e-12)
    boost_terms = ("canelazo", "cóctel", "coctel", "mojito", "lulo", "sour", "canela")
    for id_img, desc, ruta, sim_img in cur.fetchall():
        dvec = clip_text.encode([desc], convert_to_numpy=True, normalize_embeddings=True)[0]
        sim_desc = float(np.dot(qn, dvec))
        dl = desc.lower()
        lex = 0.12 * sum(1 for t in boost_terms if t in dl)
        if "canelazo" in dl:
            lex += 0.15
        score = 0.50 * float(sim_img) + 0.50 * sim_desc + lex
        texto_imagen.append(
            {
                "id_img": id_img,
                "descripcion": desc,
                "ruta_archivo": ruta,
                "score": round(score, 4),
                "sim_img": round(float(sim_img), 4),
                "sim_desc": round(sim_desc, 4),
            }
        )
    texto_imagen.sort(key=lambda r: r["score"], reverse=True)
    texto_imagen = texto_imagen[:5]

    # híbrida: promoción vigente + semántica de hamburguesa 2x1
    qh = "2x1 de hamburguesa los lunes"
    hvec = text_model.encode([qh], convert_to_numpy=True, normalize_embeddings=True)[0].tolist()
    extra = """
        JOIN documento_promocion dp ON dp.id_doc = d.id_doc
        JOIN promocion pr ON pr.id_promocion = dp.id_promocion
          AND CURRENT_DATE BETWEEN pr.fecha_inicio AND pr.fecha_fin
    """
    hibrida_promo = _search_text(cur, hvec, "sentence-aware", k=5, hybrid_sql_extra=extra)

    qe = "qué se recomienda comer en el Jueves de trova y promoción"
    evec = text_model.encode([qe], convert_to_numpy=True, normalize_embeddings=True)[0].tolist()
    extra_ev = """
        JOIN documento_evento de ON de.id_doc = d.id_doc
        JOIN evento ev ON ev.id_evento = de.id_evento AND ev.nombre ILIKE %s
    """
    hibrida_evento = _search_text(
        cur, evec, "sentence-aware", k=5, hybrid_sql_extra=extra_ev, params=("%trova%",)
    )

    extra_disp = """
        JOIN documento_producto dpr ON dpr.id_doc = d.id_doc
        JOIN producto p ON p.id_producto = dpr.id_producto AND p.estado='activo'
    """
    qdisp = "plato de trucha disponible"
    dvec = text_model.encode([qdisp], convert_to_numpy=True, normalize_embeddings=True)[0].tolist()
    hibrida_disp = _search_text(cur, dvec, "sentence-aware", k=5, hybrid_sql_extra=extra_disp)

    payload = {
        "texto_texto": texto_texto,
        "texto_imagen": texto_imagen,
        "hibrida_promo_vigente": hibrida_promo,
        "hibrida_evento": hibrida_evento,
        "hibrida_producto_activo": hibrida_disp,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "consultas_vectoriales.json").write_text(
        json.dumps(payload, default=str, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    conn.close()
    print("Vectoriales/híbridas OK")
    return payload


if __name__ == "__main__":
    run_sql()
    run_vectoriales()
