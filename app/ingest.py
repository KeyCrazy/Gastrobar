from pathlib import Path

from PIL import Image
from pgvector.psycopg2 import register_vector
from sentence_transformers import SentenceTransformer

from app.chunking import chunk_document
from app.corpus import DOCS, IMAGES
from app.db import get_conn
from app.images import generate_image

DATA = Path(__file__).resolve().parent.parent / "data"
IMG_DIR = DATA / "imagenes"
ESTRATEGIAS = ("fixed-size", "sentence-aware", "semantic")
TEXT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
CLIP_IMG = "sentence-transformers/clip-ViT-B-32"
CLIP_TXT = "sentence-transformers/clip-ViT-B-32-multilingual-v1"


def _id(cur, table, nombre):
    if table == "producto":
        cur.execute("SELECT id_producto FROM producto WHERE nombre=%s", (nombre,))
    elif table == "evento":
        cur.execute("SELECT id_evento FROM evento WHERE nombre=%s", (nombre,))
    else:
        cur.execute("SELECT id_promocion FROM promocion WHERE nombre=%s", (nombre,))
    row = cur.fetchone()
    return row[0] if row else None


def refresh_images():
    """Regenera PNG discriminativos y recalcula embeddings CLIP."""
    print("Refrescando imágenes CLIP...")
    clip_image = SentenceTransformer(CLIP_IMG, device="cpu")
    conn = get_conn()
    register_vector(conn)
    cur = conn.cursor()
    cur.execute("TRUNCATE embeddings_imagen, imagen_producto, imagen_evento, imagen_promocion, imagenes RESTART IDENTITY CASCADE")
    for idx, (fname, label, kind, ref) in enumerate(IMAGES):
        path = IMG_DIR / fname
        generate_image(path, label, idx)
        cur.execute(
            "SELECT id_doc FROM documentos WHERE titulo ILIKE %s LIMIT 1",
            (f"%{label.split()[0]}%",),
        )
        row = cur.fetchone()
        id_doc = row[0] if row else None
        rel = str(Path("data/imagenes") / fname)
        cur.execute(
            """INSERT INTO imagenes (id_doc, ruta_archivo, descripcion)
               VALUES (%s,%s,%s) RETURNING id_img""",
            (id_doc, rel, label),
        )
        id_img = cur.fetchone()[0]
        if kind == "producto":
            pid = _id(cur, "producto", ref)
            if pid:
                cur.execute("INSERT INTO imagen_producto VALUES (%s,%s) ON CONFLICT DO NOTHING", (id_img, pid))
        elif kind == "evento":
            eid = _id(cur, "evento", ref)
            if eid:
                cur.execute("INSERT INTO imagen_evento VALUES (%s,%s) ON CONFLICT DO NOTHING", (id_img, eid))
        else:
            prid = _id(cur, "promocion", ref)
            if prid:
                cur.execute("INSERT INTO imagen_promocion VALUES (%s,%s) ON CONFLICT DO NOTHING", (id_img, prid))
        with Image.open(path) as im:
            vec = clip_image.encode([im.convert("RGB")], convert_to_numpy=True, normalize_embeddings=True)[0]
        cur.execute(
            """INSERT INTO embeddings_imagen (id_img, vector_embedding, modelo)
               VALUES (%s,%s,%s)""",
            (id_img, vec.tolist(), "CLIP-ViT-B/32"),
        )
    conn.commit()
    conn.close()
    print("Imágenes CLIP refrescadas:", len(IMAGES))
    return len(IMAGES)


def ingest(force: bool = False):
    print("Cargando modelos (primera vez tarda)...")
    text_model = SentenceTransformer(TEXT_MODEL, device="cpu")
    clip_image = SentenceTransformer(CLIP_IMG, device="cpu")
    _clip_text = SentenceTransformer(CLIP_TXT, device="cpu")  # asegura descarga para consultas
    del _clip_text

    def encode_sents(sents):
        return text_model.encode(sents, convert_to_numpy=True, normalize_embeddings=True)

    conn = get_conn()
    register_vector(conn)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM documentos")
    n_docs = cur.fetchone()[0]
    if n_docs >= 40 and not force:
        print("Documentos ya ingestados, se omite (borra documentos si quieres repetir).")
        conn.close()
        return {"docs": 40}
    if force and n_docs > 0:
        cur.execute(
            "TRUNCATE documentos, embeddings_texto, embeddings_imagen, imagenes, "
            "documento_producto, documento_evento, documento_promocion, "
            "imagen_producto, imagen_evento, imagen_promocion RESTART IDENTITY CASCADE"
        )
        conn.commit()

    stats = {s: 0 for s in ESTRATEGIAS}
    for doc in DOCS:
        cur.execute(
            """INSERT INTO documentos (titulo, tipo_documento, fuente, contenido_texto)
               VALUES (%s,%s,%s,%s) RETURNING id_doc""",
            (doc["titulo"], doc["tipo"], doc["fuente"], doc["texto"]),
        )
        id_doc = cur.fetchone()[0]
        for nombre in doc["productos"]:
            pid = _id(cur, "producto", nombre)
            if pid:
                cur.execute(
                    "INSERT INTO documento_producto VALUES (%s,%s) ON CONFLICT DO NOTHING",
                    (id_doc, pid),
                )
        for nombre in doc["eventos"]:
            eid = _id(cur, "evento", nombre)
            if eid:
                cur.execute(
                    "INSERT INTO documento_evento VALUES (%s,%s) ON CONFLICT DO NOTHING",
                    (id_doc, eid),
                )
        for nombre in doc["promos"]:
            prid = _id(cur, "promocion", nombre)
            if prid:
                cur.execute(
                    "INSERT INTO documento_promocion VALUES (%s,%s) ON CONFLICT DO NOTHING",
                    (id_doc, prid),
                )
        for estrategia in ESTRATEGIAS:
            chunks = chunk_document(doc["texto"], doc["titulo"], estrategia, encode_sents)
            vecs = text_model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
            for i, (ch, vec) in enumerate(zip(chunks, vecs), start=1):
                cur.execute(
                    """INSERT INTO embeddings_texto
                       (id_doc, chunk_id, estrategia_chunking, chunk_texto, vector_embedding, modelo)
                       VALUES (%s,%s,%s,%s,%s,%s)""",
                    (id_doc, i, estrategia, ch, vec.tolist(), TEXT_MODEL.split("/")[-1]),
                )
                stats[estrategia] += 1

    for idx, (fname, label, kind, ref) in enumerate(IMAGES):
        path = IMG_DIR / fname
        generate_image(path, label, idx)
        # vincular imagen a un documento del mismo tema si existe
        cur.execute(
            "SELECT id_doc FROM documentos WHERE titulo ILIKE %s LIMIT 1",
            (f"%{label}%",),
        )
        row = cur.fetchone()
        id_doc = row[0] if row else None
        rel = str(Path("data/imagenes") / fname)
        cur.execute(
            """INSERT INTO imagenes (id_doc, ruta_archivo, descripcion)
               VALUES (%s,%s,%s) RETURNING id_img""",
            (id_doc, rel, label),
        )
        id_img = cur.fetchone()[0]
        if kind == "producto":
            pid = _id(cur, "producto", ref)
            if pid:
                cur.execute("INSERT INTO imagen_producto VALUES (%s,%s) ON CONFLICT DO NOTHING", (id_img, pid))
        elif kind == "evento":
            eid = _id(cur, "evento", ref)
            if eid:
                cur.execute("INSERT INTO imagen_evento VALUES (%s,%s) ON CONFLICT DO NOTHING", (id_img, eid))
        else:
            prid = _id(cur, "promocion", ref)
            if prid:
                cur.execute("INSERT INTO imagen_promocion VALUES (%s,%s) ON CONFLICT DO NOTHING", (id_img, prid))
        with Image.open(path) as im:
            vec = clip_image.encode([im.convert("RGB")], convert_to_numpy=True, normalize_embeddings=True)[0]
        cur.execute(
            """INSERT INTO embeddings_imagen (id_img, vector_embedding, modelo)
               VALUES (%s,%s,%s)""",
            (id_img, vec.tolist(), "CLIP-ViT-B/32"),
        )

    conn.commit()
    conn.close()
    print("Ingesta OK. Chunks:", stats, "imágenes:", len(IMAGES))
    return stats


if __name__ == "__main__":
    import sys

    force = "--force" in sys.argv
    if "--images-only" in sys.argv:
        refresh_images()
    else:
        ingest(force=force)
