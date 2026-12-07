import os
import re
from openai import OpenAI
from sentence_transformers import SentenceTransformer

from app.db import get_conn

TEXT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
STOP = {
    "de", "la", "el", "los", "las", "un", "una", "y", "o", "en", "a", "que", "del", "al",
    "se", "con", "por", "para", "es", "son", "su", "sus", "lo", "como", "qué", "cual", "cuál",
    "hay", "tiene", "tienen", "tipo", "tipos", "clase", "clases",
}


def _q_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-záéíóúñ0-9]+", text.lower()) if len(t) > 2 and t not in STOP}


def _looks_like_catalog_question(question: str) -> bool:
    q = question.lower()
    return any(
        x in q
        for x in (
            "qué tipo", "que tipo", "qué tipos", "que tipos",
            "qué hay", "que hay", "cuáles hay", "cuales hay",
            "qué productos", "que productos", "qué bebidas", "que bebidas",
            "marca", "en carta", "disponible",
        )
    )


def _sql_product_context(cur, question: str) -> list[str]:
    """Para preguntas de catálogo, aporta filas reales de producto (híbrido SQL+RAG)."""
    toks = sorted(_q_tokens(question), key=len, reverse=True)
    if not toks:
        return []
    # buscar por cada token informativo; priorizar el más largo (ej. aguardiente)
    rows = []
    seen = set()
    for tok in toks[:4]:
        cur.execute(
            """
            SELECT nombre, descripcion, precio_venta, estado
            FROM producto
            WHERE estado = 'activo'
              AND (nombre ILIKE %s OR descripcion ILIKE %s)
            ORDER BY nombre
            LIMIT 8
            """,
            (f"%{tok}%", f"%{tok}%"),
        )
        for nombre, desc, precio, estado in cur.fetchall():
            if nombre in seen:
                continue
            seen.add(nombre)
            rows.append(
                f"[Catálogo SQL producto] {nombre}: {desc}. Precio {precio}. Estado {estado}."
            )
    return rows


def retrieve(cur, question: str, estrategia: str, text_model, k=6):
    vec = text_model.encode([question], convert_to_numpy=True, normalize_embeddings=True)[0].tolist()
    cur.execute(
        """
        SELECT e.id_embedding, e.chunk_texto, d.titulo, d.tipo_documento,
               1 - (e.vector_embedding <=> %s::vector) AS score
        FROM embeddings_texto e
        JOIN documentos d ON d.id_doc = e.id_doc
        WHERE e.estrategia_chunking = %s
        ORDER BY e.vector_embedding <=> %s::vector
        LIMIT %s
        """,
        (vec, estrategia, vec, max(k * 8, 48)),
    )
    cols = [d[0] for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    qtoks = _q_tokens(question)
    catalog = _looks_like_catalog_question(question)
    for r in rows:
        titulo = (r["titulo"] or "").lower()
        blob = (titulo + " " + r["chunk_texto"]).lower()
        hits = sum(1 for t in qtoks if t in blob)
        title_hits = sum(1 for t in qtoks if t in titulo)
        boosted = float(r["score"]) + 0.04 * hits + 0.14 * title_hits
        if title_hits >= 1 and "ficha de producto" in titulo:
            boosted += 0.12
        if catalog and (r.get("tipo_documento") or "").lower() == "producto":
            boosted += 0.10
        if catalog and "ingrediente:" in titulo:
            boosted -= 0.06
        r["score"] = min(max(boosted, 0.0), 0.9999)
    rows.sort(key=lambda x: x["score"], reverse=True)
    return vec, rows[:k]


def _extractive(question: str, contexts: list[str]) -> str:
    qtoks = _q_tokens(question)
    # si hay líneas de catálogo SQL, resumirlas primero (respuesta directa)
    sql_lines = [c for c in contexts if c.startswith("[Catálogo SQL producto]")]
    if sql_lines and _looks_like_catalog_question(question):
        names = []
        for line in sql_lines:
            # "[Catálogo SQL producto] Nombre: ..."
            m = re.match(r"\[Catálogo SQL producto\]\s*([^:]+):", line)
            if m:
                names.append(m.group(1).strip())
        if names:
            return "En carta: " + "; ".join(names) + "."

    sents = []
    for ctx in contexts:
        for s in re.split(r"(?<=[.!?])\s+", ctx):
            s = s.strip()
            if len(s) < 25:
                continue
            score = sum(1 for t in qtoks if t in s.lower())
            if "tipo de" in s.lower() or "única marca" in s.lower() or "en carta" in s.lower():
                score += 2
            sents.append((score, s))
    sents.sort(key=lambda x: x[0], reverse=True)
    picked = [s for sc, s in sents if sc > 0][:3]
    if not picked:
        picked = [contexts[0][:400]] if contexts else ["No hay contexto recuperado."]
    return " ".join(picked)


def generate_answer(question: str, contexts: list[str]) -> str:
    key = os.getenv("GROQ_API_KEY", "")
    extractive = _extractive(question, contexts)
    ctx = "\n\n".join(f"- {c}" for c in contexts)
    prompt = (
        "Eres el asistente del Gastrobar Caldas. Responde en español, breve y concreto.\n"
        "Usa la información del contexto (incluye filas [Catálogo SQL producto] si aparecen).\n"
        "Si preguntan qué tipo/marca/producto hay, nombra el producto exacto de la carta.\n"
        "Si el contexto trae datos parciales, responde con eso.\n"
        "Solo di que no aparece si el contexto no tiene NADA relacionado con la pregunta.\n"
        "No inventes precios ni reglas que no estén escritas.\n\n"
        f"Contexto:\n{ctx}\n\nPregunta: {question}\nRespuesta:"
    )
    if not key:
        return extractive
    client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1"))
    model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=280,
        )
        text = (resp.choices[0].message.content or "").strip()
        if not text:
            return extractive
        if "no aparece" in text.lower() and len(extractive) > 40:
            return extractive
        return text
    except Exception:
        return extractive


def rag_answer(question: str, estrategia: str = "sentence-aware", k=6):
    text_model = SentenceTransformer(TEXT_MODEL, device="cpu")
    conn = get_conn()
    cur = conn.cursor()
    _vec, rows = retrieve(cur, question, estrategia, text_model, k)
    contexts = [r["chunk_texto"] for r in rows]
    # híbrido: anteponer productos SQL cuando la pregunta es de catálogo
    sql_ctx = _sql_product_context(cur, question)
    if sql_ctx:
        contexts = sql_ctx + contexts
    answer = generate_answer(question, contexts)
    conn.close()
    return answer, rows
