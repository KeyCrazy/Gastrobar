import json
import os
import re
import time
from pathlib import Path

from openai import OpenAI
from sentence_transformers import SentenceTransformer

from app.db import get_conn
from app.rag import generate_answer, retrieve

OUT = Path(__file__).resolve().parent.parent / "outputs"
TEXT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
ESTRATEGIAS = ("fixed-size", "sentence-aware", "semantic")
STOP = {
    "de", "la", "el", "los", "las", "un", "una", "y", "o", "en", "a", "que", "del", "al",
    "se", "con", "por", "para", "es", "son", "su", "sus", "lo", "como", "más", "mas",
    "qué", "cual", "cuál", "quien", "quién", "hay", "tiene", "pueden", "puede", "ser",
}


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-záéíóúñ0-9]+", text.lower()) if len(t) > 2 and t not in STOP}


def context_recall(ground_truth: str, contexts: list[str]) -> float:
    gt = _tokens(ground_truth)
    if not gt:
        return 0.0
    ctx = _tokens(" ".join(contexts))
    return round(len(gt & ctx) / len(gt), 3)


def faithfulness(answer: str, contexts: list[str]) -> float:
    """Proporción de tokens informativos de la respuesta que aparecen en el contexto."""
    # quitar prefijos de fallback
    clean = re.sub(r"\(Fallback sin LLM:.*?\)", " ", answer, flags=re.S)
    clean = clean.replace("Respuesta extractiva:", " ")
    ans = _tokens(clean)
    if not ans:
        return 0.0
    ctx = _tokens(" ".join(contexts))
    if "aparece" in clean.lower() and "fuentes" in clean.lower() and len(ans) < 8:
        # respuesta evasiva: fidelidad alta al prompt pero no útil; puntuar por no inventar
        return 1.0 if not (_tokens(clean) - ctx - {"aparece", "fuentes", "no", "contexto"}) else 0.7
    return round(len(ans & ctx) / len(ans), 3)


def answer_relevancy(question: str, answer: str, ground_truth: str) -> float:
    """Qué tanto la respuesta cubre tokens de la pregunta y del ground_truth."""
    clean = re.sub(r"\(Fallback sin LLM:.*?\)", " ", answer, flags=re.S)
    ans = _tokens(clean)
    if not ans:
        return 0.0
    target = _tokens(question) | _tokens(ground_truth)
    if not target:
        return 0.0
    return round(len(ans & target) / len(target), 3)


def local_scores(question: str, answer: str, contexts: list[str], ground_truth: str) -> dict:
    return {
        "faithfulness": faithfulness(answer, contexts),
        "answer_relevancy": answer_relevancy(question, answer, ground_truth),
        "context_recall": context_recall(ground_truth, contexts),
        "modelo": "local-ragas-proxy",
    }


def llm_scores(question: str, answer: str, contexts: list[str], ground_truth: str) -> dict | None:
    key = os.getenv("GROQ_API_KEY", "")
    if not key:
        return None
    client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1"))
    model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
    ctx = "\n".join(contexts)[:3500]
    prompt = (
        "Devuelve ÚNICAMENTE un JSON válido en una línea, sin markdown:\n"
        '{"faithfulness":0.0,"answer_relevancy":0.0,"context_recall":0.0}\n'
        "faithfulness=respuesta apoyada en el contexto; "
        "answer_relevancy=responde la pregunta; "
        "context_recall=el contexto cubre el ground_truth.\n\n"
        f"Pregunta: {question}\nGround truth: {ground_truth}\n"
        f"Contexto: {ctx}\nRespuesta: {answer}\nJSON:"
    )
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=80,
        )
        raw = (resp.choices[0].message.content or "").strip()
        start, end = raw.find("{"), raw.rfind("}")
        if start < 0 or end < 0:
            return None
        data = json.loads(raw[start : end + 1])
        return {
            "faithfulness": float(data["faithfulness"]),
            "answer_relevancy": float(data["answer_relevancy"]),
            "context_recall": float(data["context_recall"]),
            "modelo": model,
        }
    except Exception:
        return None


def score_row(question: str, answer: str, contexts: list[str], ground_truth: str) -> dict:
    base = local_scores(question, answer, contexts, ground_truth)
    judged = llm_scores(question, answer, contexts, ground_truth)
    if not judged:
        return base
    # mezcla: LLM si es coherente; nunca tapar diferencias locales con un solo número
    return {
        "faithfulness": round(0.5 * judged["faithfulness"] + 0.5 * base["faithfulness"], 3),
        "answer_relevancy": round(0.5 * judged["answer_relevancy"] + 0.5 * base["answer_relevancy"], 3),
        "context_recall": round(0.5 * judged["context_recall"] + 0.5 * base["context_recall"], 3),
        "modelo": judged["modelo"] + "+local",
    }


def evaluate(clear_previous: bool = True):
    text_model = SentenceTransformer(TEXT_MODEL, device="cpu")
    conn = get_conn()
    cur = conn.cursor()
    if clear_previous:
        cur.execute("TRUNCATE consultas, query_embeddings, resultados, evaluaciones RESTART IDENTITY CASCADE")
        conn.commit()

    cur.execute("SELECT id_usuario FROM usuarios WHERE rol='auditor' LIMIT 1")
    id_usuario = cur.fetchone()[0]
    cur.execute("SELECT id_pregunta, texto_pregunta, ground_truth, categoria FROM preguntas WHERE activa ORDER BY id_pregunta")
    preguntas = cur.fetchall()

    rows_out = []
    for estrategia in ESTRATEGIAS:
        t0 = time.time()
        for id_preg, texto, gt, cat in preguntas:
            vec, retrieved = retrieve(cur, texto, estrategia, text_model, k=8)
            contexts = [r["chunk_texto"] for r in retrieved]
            answer = generate_answer(texto, contexts)
            scores = score_row(texto, answer, contexts, gt)
            cur.execute(
                """INSERT INTO consultas (id_usuario, id_pregunta, texto_pregunta, estrategia_chunking)
                   VALUES (%s,%s,%s,%s) RETURNING id_consulta""",
                (id_usuario, id_preg, texto, estrategia),
            )
            id_consulta = cur.fetchone()[0]
            cur.execute(
                """INSERT INTO query_embeddings (id_consulta, espacio, modelo, vector_texto)
                   VALUES (%s,'texto',%s,%s)""",
                (id_consulta, TEXT_MODEL.split("/")[-1], vec),
            )
            for pos, r in enumerate(retrieved, start=1):
                cur.execute(
                    """INSERT INTO resultados (id_consulta, id_embedding, posicion, score_similitud)
                       VALUES (%s,%s,%s,%s)""",
                    (id_consulta, r["id_embedding"], pos, round(float(r["score"]), 4)),
                )
            cur.execute(
                """INSERT INTO evaluaciones (id_consulta, faithfulness, answer_relevancy, context_recall, modelo_eval)
                   VALUES (%s,%s,%s,%s,%s)""",
                (
                    id_consulta,
                    scores["faithfulness"],
                    scores["answer_relevancy"],
                    scores["context_recall"],
                    str(scores["modelo"])[:100],
                ),
            )
            rows_out.append(
                {
                    "estrategia": estrategia,
                    "categoria": cat,
                    "pregunta": texto,
                    "respuesta": answer,
                    "scores": scores,
                    "n_chunks_recuperados": len(retrieved),
                    "top_titulo": retrieved[0]["titulo"] if retrieved else None,
                }
            )
            print(estrategia, cat, scores, "| top:", (retrieved[0]["titulo"] if retrieved else None))
            time.sleep(0.4)  # suavizar rate limit Groq
        print(estrategia, "tiempo s", round(time.time() - t0, 1))
        conn.commit()

    cur.execute(
        """
        SELECT c.estrategia_chunking,
               ROUND(AVG(e.faithfulness)::numeric,3) AS faithfulness,
               ROUND(AVG(e.answer_relevancy)::numeric,3) AS answer_relevancy,
               ROUND(AVG(e.context_recall)::numeric,3) AS context_recall,
               COUNT(*) AS n
        FROM evaluaciones e
        JOIN consultas c ON c.id_consulta = e.id_consulta
        GROUP BY c.estrategia_chunking
        ORDER BY 1
        """
    )
    cols = [d[0] for d in cur.description]
    summary = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.execute(
        """
        SELECT estrategia_chunking, COUNT(*) AS chunks, ROUND(AVG(length(chunk_texto))::numeric,1) AS chars_promedio
        FROM embeddings_texto GROUP BY 1 ORDER BY 1
        """
    )
    chunk_stats = [dict(zip([d[0] for d in cur.description], r)) for r in cur.fetchall()]
    conn.close()

    payload = {"detalle": rows_out, "resumen": summary, "chunks": chunk_stats}
    OUT.mkdir(exist_ok=True)
    (OUT / "ragas_experimento.json").write_text(
        json.dumps(payload, default=str, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Resumen:", summary)
    return payload


if __name__ == "__main__":
    evaluate()
