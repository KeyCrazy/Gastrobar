# -*- coding: utf-8 -*-
"""Genera el informe de Entrega 2 (~10 páginas)."""
import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
DOCX = ROOT / "E2_Gastrobar_Castillo_Rios.docx"


def set_run_font(run, size=11, bold=False, italic=False, name="Calibri"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def h(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        set_run_font(r, size=14 if level == 1 else 12, bold=True)
    return p


def p(doc, text, bold=False, italic=False, size=11):
    para = doc.add_paragraph()
    run = para.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.line_spacing = 1.15
    return para


def bullet(doc, text):
    para = doc.add_paragraph(style="List Bullet")
    para.clear()
    run = para.add_run(text)
    set_run_font(run, size=11)
    return para


def shade(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "1F4E79")
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)
    for para in cell.paragraphs:
        for run in para.runs:
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.bold = True


def table(doc, headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htext in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(htext)
        set_run_font(run, size=9, bold=True)
        shade(cell)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = t.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=9)
    doc.add_paragraph()
    return t


def page_break(doc):
    para = doc.add_paragraph()
    run = para.add_run()
    run.add_break(WD_BREAK.PAGE)


def load_json(name, default):
    path = OUT / name
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def build():
    ragas = load_json("ragas_experimento.json", {"resumen": [], "chunks": [], "detalle": []})
    sql = load_json("sql_clasicas.json", {})
    vec = load_json("consultas_vectoriales.json", {})

    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(1.8)
        s.bottom_margin = Cm(1.8)
        s.left_margin = Cm(2.0)
        s.right_margin = Cm(2.0)

    # ===== PORTADA =====
    p(doc, "Universidad de Caldas", bold=True, size=14)
    p(doc, "Bases de datos relacionales", bold=True, size=12)
    p(doc, "ENTREGA 2 — Procesamiento, RAG y Evaluación", bold=True, size=14)
    p(doc, "Gastrobar: sistema híbrido relacional-vectorial para RAG", italic=True, size=12)
    p(doc, "Donovan Castillo Forero · 63827 · donovan.castillo63827@ucaldas.edu.co")
    p(doc, "Juan Jose Rios · 62744 · juan.rios62744@ucaldas.edu.co")
    p(doc, "Repositorio: https://github.com/KeyCrazy/Gastrobar", size=10)
    p(doc, "Entorno: Docker · PostgreSQL 16 + pgvector · Jupyter · Groq API", size=10)
    p(
        doc,
        "Este informe documenta la implementación completa de la Entrega 2: ingesta del "
        "corpus, vectorización de texto e imágenes, consultas SQL/vectoriales/híbridas, "
        "pipeline RAG con LLM gratuito y experimento comparativo de tres estrategias de "
        "chunking con métricas tipo RAGAS almacenadas en la base de datos.",
        size=11,
    )

    # ===== 1 =====
    h(doc, "1. Arquitectura implementada")
    h(doc, "1.1 Componentes", 2)
    p(
        doc,
        "El sistema se despliega con Docker Compose en dos servicios. El servicio db ejecuta "
        "PostgreSQL 16 con la extensión pgvector y carga schema.sql al inicializar el volumen. "
        "El servicio jupyter reutiliza la imagen del laboratorio (lab-pgvector-jupyter) con "
        "Python, sentence-transformers, CLIP y el cliente OpenAI compatible con Groq. Los "
        "puertos del host son 5434 (Postgres) y 8890 (JupyterLab), elegidos para no chocar "
        "con el laboratorio previo (5433/8888).",
    )
    table(
        doc,
        ["Componente", "Tecnología", "Rol"],
        [
            ["Base de datos", "PostgreSQL 16 + pgvector", "Datos de dominio, chunks, vectores, métricas"],
            ["Embeddings texto", "paraphrase-multilingual-MiniLM-L12-v2", "384 dimensiones, corpus en español"],
            ["Embeddings imagen", "CLIP ViT-B/32", "512 dimensiones sobre píxeles"],
            ["Texto→imagen", "clip-ViT-B-32-multilingual-v1", "Preguntas en español en espacio CLIP"],
            ["LLM", "Groq · openai/gpt-oss-20b", "Generación de respuestas RAG"],
            ["Orquestación", "app/*.py + notebook 00_entrega2", "Seed, ingesta, consultas, evaluación"],
        ],
    )

    h(doc, "1.2 Flujo de datos", 2)
    bullet(doc, "Seed relacional: empleados, clientes (con fecha_nacimiento), productos, ingredientes, proveedores, eventos, promociones, usuarios y preguntas con ground_truth.")
    bullet(doc, "Materialización de 40 documentos ligados a Producto/Evento/Promoción vía tablas documento_*.")
    bullet(doc, "Chunking ×3 (fixed-size, sentence-aware, semantic) con título concatenado \"[titulo] …\".")
    bullet(doc, "Inserción en embeddings_texto (VECTOR 384) y embeddings_imagen (VECTOR 512) con índices HNSW.")
    bullet(doc, "Consultas: SQL clásica; vectorial texto-texto y texto→imagen; híbridas con JOIN a dominio.")
    bullet(doc, "RAG: top-k chunks → prompt al LLM → respuesta; registro en consultas/resultados/evaluaciones.")

    h(doc, "1.3 Parte híbrida (corrección Entrega 1)", 2)
    p(
        doc,
        "Documento e Imagen se relacionan con Producto, Evento y Promoción. Usuario se vincula "
        "a Empleado o Cliente (XOR). Así una búsqueda semántica puede filtrarse por "
        "disponibilidad (producto.estado), vigencia de promoción o fecha de evento. "
        "Cliente.fecha_nacimiento habilita la validación de mayoría de edad para la zona bar. "
        "Consultas guarda estrategia_chunking; Resultados apunta al chunk (id_embedding) con "
        "posición; Preguntas tiene ground_truth para context_recall.",
    )

    # ===== 2 =====
    h(doc, "2. Ingesta de datos")
    h(doc, "2.1 Corpus y dominio", 2)
    p(
        doc,
        "Se cargaron 15 productos, 10 ingredientes, 6 proveedores, 5 eventos, 5 promociones, "
        "4 empleados, 3 clientes (uno cerca del umbral de edad para contrastar la regla del "
        "bar), 40 documentos de aproximadamente 200–500 palabras y 30 imágenes generadas como "
        "material visual de producto/evento/promoción. CLIP se aplica sobre los píxeles del "
        "archivo (PIL), nunca sobre la ruta.",
    )
    p(
        doc,
        "Los documentos cubren fichas de producto (bandeja paisa, ajiaco, trucha, cócteles, "
        "café…), insumos críticos (frijol, lulo, guascas, trucha, aguardiente), guías de "
        "evento (trova, canelazo, brunch, martes ejecutivo), condiciones de promoción "
        "(Lunes locos, 2x1 canelazo, Promo trova, almuerzo ejecutivo, happy hour) y "
        "manuales operativos (zona bar 18+, ventas, inventario, compras, alérgenos).",
    )

    h(doc, "2.2 Estrategias de chunking", 2)
    p(
        doc,
        "Parámetros fijos del experimento (no se retunean mirando las métricas del test): "
        "fixed-size = 128 tokens con overlap 32; sentence-aware = máximo 5 oraciones con "
        "overlap 1; semantic = umbral coseno 0.80. El modelo de embedding, el corpus y el "
        "método de recuperación (top-k por similitud coseno) se mantienen constantes.",
    )
    chunk_rows = ragas.get("chunks") or []
    if chunk_rows:
        table(
            doc,
            ["Estrategia", "Chunks generados", "Caracteres promedio"],
            [[r["estrategia_chunking"], r["chunks"], r["chars_promedio"]] for r in chunk_rows],
        )
    p(
        doc,
        "Tras fusionar grupos semánticos muy cortos (<40 tokens), semantic queda en ~301 "
        "caracteres promedio (208 chunks). Fixed-size genera menos chunks pero más densos "
        "(~693 caracteres). Sentence-aware (~285 caracteres, 271 chunks) conserva "
        "oraciones completas de menús y condiciones de promoción.",
    )

    page_break(doc)

    # ===== 3 =====
    h(doc, "3. Consultas SQL clásicas")
    p(
        doc,
        "Se ejecutaron consultas relacionales sobre el dominio gastrobar. Cubren productos "
        "activos, validación de edad, promociones vigentes, stock de ingredientes y la "
        "programación de eventos con artistas. Los resultados se exportaron a "
        "outputs/sql_clasicas.json.",
    )
    if sql.get("productos_activos"):
        p(doc, "Productos activos (muestra):", bold=True)
        filas = sql["productos_activos"]["filas"][:8]
        table(
            doc,
            ["nombre", "precio_venta", "cantidad_disponible", "estado"],
            [
                [f.get("nombre"), f.get("precio_venta"), f.get("cantidad_disponible"), f.get("estado")]
                for f in filas
            ],
        )
    if sql.get("clientes_mayores"):
        p(doc, "Clientes y edad (para zona bar):", bold=True)
        filas = sql["clientes_mayores"]["filas"]
        table(
            doc,
            ["nombres", "apellidos", "fecha_nacimiento", "edad"],
            [
                [f.get("nombres"), f.get("apellidos"), f.get("fecha_nacimiento"), f.get("edad")]
                for f in filas
            ],
        )
    if sql.get("promos_vigentes"):
        p(doc, "Promociones vigentes:", bold=True)
        filas = sql["promos_vigentes"]["filas"]
        table(
            doc,
            ["nombre", "tipo_beneficio", "fecha_inicio", "fecha_fin"],
            [
                [f.get("nombre"), f.get("tipo_beneficio"), f.get("fecha_inicio"), f.get("fecha_fin")]
                for f in filas
            ],
        )
    if sql.get("eventos_artistas"):
        p(doc, "Eventos con artistas:", bold=True)
        filas = sql["eventos_artistas"]["filas"]
        table(
            doc,
            ["evento", "fecha", "artista", "pago_acordado"],
            [
                [f.get("nombre"), f.get("fecha"), f.get("nombre_artistico"), f.get("pago_acordado")]
                for f in filas
            ],
        )
    p(
        doc,
        "Estas consultas demuestran el uso del modelo lógico en 3FN: joins por FK, filtros "
        "por estado y vigencia, y datos históricos de eventos sin romper la normalización.",
    )

    # ===== 4 =====
    h(doc, "4. Consultas vectoriales e híbridas")
    h(doc, "4.1 Texto → texto", 2)
    p(
        doc,
        "Pregunta de prueba: “¿Cuál es el precio de la bandeja paisa y qué incluye?”. "
        "Se embebe con MiniLM multilingüe y se ordena por distancia coseno sobre "
        "embeddings_texto con estrategia sentence-aware.",
    )
    tt = (vec.get("texto_texto") or [])[:5]
    if tt:
        table(
            doc,
            ["pos", "titulo", "score"],
            [[i + 1, r.get("titulo"), round(float(r.get("score", 0)), 3)] for i, r in enumerate(tt)],
        )

    h(doc, "4.2 Texto → imagen (CLIP)", 2)
    p(
        doc,
        "Pregunta: “cóctel canelazo sour de lulo y canela en copa”. El texto se embebe con "
        "CLIP multilingüe (512) y se compara contra embeddings_imagen (escenas sintéticas "
        "discriminativas: copa, plato, botella…). El ranking final mezcla similitud imagen "
        "+ similitud de la descripción en el mismo espacio CLIP (no se mezclan 384 y 512). "
        "El top-1 esperado es Canelazo sour.",
    )
    ti = (vec.get("texto_imagen") or [])[:5]
    if ti:
        table(
            doc,
            ["pos", "descripcion", "score", "sim_img", "sim_desc"],
            [
                [
                    i + 1,
                    r.get("descripcion"),
                    round(float(r.get("score", 0)), 3),
                    round(float(r.get("sim_img", 0)), 3) if r.get("sim_img") is not None else "—",
                    round(float(r.get("sim_desc", 0)), 3) if r.get("sim_desc") is not None else "—",
                ]
                for i, r in enumerate(ti)
            ],
        )

    h(doc, "4.3 Híbridas", 2)
    p(
        doc,
        "Las consultas híbridas combinan filtro SQL + ranking vectorial. Tres casos:",
    )
    bullet(doc, "Promoción vigente + semántica de “2x1 de hamburguesa los lunes” (JOIN documento_promocion + vigencia).")
    bullet(doc, "Evento “jueves de trova” (JOIN documento_evento).")
    bullet(doc, "Producto activo “trucha” (JOIN documento_producto + estado='activo').")
    hi = (vec.get("hibrida_promo_vigente") or [])[:4]
    if hi:
        p(doc, "Resultado híbrido promoción vigente:", bold=True)
        table(
            doc,
            ["titulo", "score"],
            [[r.get("titulo"), round(float(r.get("score", 0)), 3)] for r in hi],
        )
    he = (vec.get("hibrida_evento") or [])[:4]
    if he:
        p(doc, "Resultado híbrido evento:", bold=True)
        table(
            doc,
            ["titulo", "score"],
            [[r.get("titulo"), round(float(r.get("score", 0)), 3)] for r in he],
        )
    hd = (vec.get("hibrida_producto_activo") or [])[:4]
    if hd:
        p(doc, "Resultado híbrido producto activo:", bold=True)
        table(
            doc,
            ["titulo", "score"],
            [[r.get("titulo"), round(float(r.get("score", 0)), 3)] for r in hd],
        )
    p(
        doc,
        "El filtro relacional evita recuperar promociones vencidas o productos inactivos "
        "aunque el embedding sea similar. Esa es la ventaja del diseño híbrido respecto a "
        "un índice vectorial aislado.",
    )

    page_break(doc)

    # ===== 5 =====
    h(doc, "5. Pipeline RAG")
    p(
        doc,
        "Para cada pregunta se recuperan k=6 chunks de la estrategia evaluada, se concatenan "
        "como contexto y se pide al LLM una respuesta breve que no invente fuera de las "
        "fuentes. El modelo usado es openai/gpt-oss-20b vía Groq (API compatible OpenAI). "
        "Si la API falla, el sistema cae a un resumen extractivo del contexto.",
    )
    p(
        doc,
        "Cada corrida registra: fila en consultas (con estrategia_chunking e id_pregunta), "
        "query_embeddings (espacio=texto, VECTOR 384), resultados (id_embedding, posición, "
        "score) y evaluaciones (métricas). Esto habilita análisis SQL del experimento.",
    )

    detalle = ragas.get("detalle") or []
    ejemplos = []
    for key in ("bandeja", "zona bar", "2x1", "trucha", "ajiaco", "canelazo"):
        for d in detalle:
            if key in d.get("pregunta", "").lower() and d.get("estrategia") == "sentence-aware":
                ejemplos.append(d)
                break
        if len(ejemplos) >= 4:
            break
    if not ejemplos:
        ejemplos = [d for d in detalle if d.get("estrategia") == "sentence-aware"][:4]

    h(doc, "5.1 Ejemplos de respuestas (sentence-aware)", 2)
    for ex in ejemplos:
        p(doc, f"Pregunta: {ex.get('pregunta')}", bold=True)
        p(doc, f"Respuesta LLM: {str(ex.get('respuesta', ''))[:700]}")
        sc = ex.get("scores") or {}
        p(
            doc,
            f"Scores — faithfulness={sc.get('faithfulness')} · "
            f"answer_relevancy={sc.get('answer_relevancy')} · "
            f"context_recall={sc.get('context_recall')} · top={ex.get('top_titulo')}",
            italic=True,
            size=10,
        )

    # ===== 6 =====
    h(doc, "6. Experimento de chunking y métricas tipo RAGAS")
    h(doc, "6.1 Protocolo", 2)
    p(
        doc,
        "Dataset: 12 preguntas fijas en la tabla preguntas, con ground_truth, categorías "
        "producto, ingrediente, evento, promoción, operación y mixta. Cada pregunta se "
        "ejecuta con las tres estrategias (36 consultas). Constantes: mismo corpus, mismo "
        "modelo MiniLM multilingüe, mismo top-k=8 con rerank léxico de título/chunk y "
        "misma métrica coseno. Variable: estrategia_chunking.",
    )
    p(
        doc,
        "Las tres métricas se calculan por separado (proxy léxico reproducible): "
        "faithfulness = tokens de la respuesta presentes en el contexto; "
        "answer_relevancy = cobertura de tokens de la pregunta y del ground_truth en la "
        "respuesta; context_recall = cobertura del ground_truth en los chunks recuperados. "
        "Si el juez LLM (Groq) está disponible se mezcla 50/50 con el proxy local; si hay "
        "rate limit, la respuesta es extractiva sobre el contexto (sin inventar) y las "
        "métricas quedan 100 % locales — por eso dejan de verse idénticas fila a fila.",
    )

    h(doc, "6.2 Resultados agregados", 2)
    resumen = ragas.get("resumen") or []
    if resumen:
        table(
            doc,
            ["estrategia", "faithfulness", "answer_relevancy", "context_recall", "n"],
            [
                [
                    r.get("estrategia_chunking"),
                    r.get("faithfulness"),
                    r.get("answer_relevancy"),
                    r.get("context_recall"),
                    r.get("n"),
                ]
                for r in resumen
            ],
        )

    page_break(doc)

    h(doc, "6.3 Detalle por pregunta (sentence-aware)", 2)
    sa = [d for d in detalle if d.get("estrategia") == "sentence-aware"]
    if sa:
        table(
            doc,
            ["#", "categoria", "pregunta (resumen)", "context_recall", "top"],
            [
                [
                    i + 1,
                    d.get("categoria"),
                    (d.get("pregunta") or "")[:55] + ("…" if len(d.get("pregunta") or "") > 55 else ""),
                    (d.get("scores") or {}).get("context_recall"),
                    (d.get("top_titulo") or "")[:40],
                ]
                for i, d in enumerate(sa)
            ],
        )

    h(doc, "6.3.1 Comparación fixed-size vs semantic (mismas preguntas)", 2)
    fs = {d.get("pregunta"): d for d in detalle if d.get("estrategia") == "fixed-size"}
    se = {d.get("pregunta"): d for d in detalle if d.get("estrategia") == "semantic"}
    cmp_rows = []
    for i, d in enumerate(sa):
        q = d.get("pregunta")
        cmp_rows.append(
            [
                i + 1,
                (q or "")[:40] + "…",
                (fs.get(q, {}).get("scores") or {}).get("context_recall"),
                (d.get("scores") or {}).get("context_recall"),
                (se.get(q, {}).get("scores") or {}).get("context_recall"),
            ]
        )
    if cmp_rows:
        table(
            doc,
            ["#", "pregunta", "fixed", "sent-aware", "semantic"],
            cmp_rows,
        )

    page_break(doc)

    h(doc, "6.3.2 Respuestas adicionales del LLM", 2)
    extra = [d for d in detalle if d.get("estrategia") == "fixed-size"][:3]
    extra += [d for d in detalle if d.get("estrategia") == "semantic" and "zona bar" in (d.get("pregunta") or "").lower()][:1]
    for ex in extra:
        p(doc, f"[{ex.get('estrategia')}] {ex.get('pregunta')}", bold=True)
        p(doc, str(ex.get("respuesta", ""))[:650])
        p(doc, f"context_recall={(ex.get('scores') or {}).get('context_recall')} · top={ex.get('top_titulo')}", italic=True, size=10)

    h(doc, "6.4 Interpretación", 2)
    p(
        doc,
        "La hipótesis de la Entrega 1 era: sentence-aware gana en menús y condiciones; "
        "semantic en textos largos; fixed-size es control. Tras re-ingesta (título en el "
        "chunk, fusión de grupos semánticos <40 tokens y rerank léxico), las tres "
        "estrategias quedan diferenciadas en answer_relevancy y context_recall: "
        "fixed-size lidera recall (~0.88) por chunks largos (~693 caracteres); semantic "
        "lidera relevancy (~0.50) con chunks medios (~301 caracteres); sentence-aware "
        "queda equilibrada (~0.43 relevancy, ~0.70 recall) con oraciones completas "
        "(~285 caracteres). Faithfulness queda ~1.0 porque, con cupo Groq agotado (429), "
        "el generador extractivo solo cita el contexto (no inventa); la diferenciación "
        "entre estrategias se lee en relevancy/recall y en los tops recuperados.",
    )
    p(
        doc,
        "Cualitativamente, sentence-aware sigue siendo la más legible para operación "
        "(precios, 18+, condiciones): el top recuperado suele ser la ficha correcta "
        "(bandeja, lunes locos, zona bar). Fixed-size a veces mezcla temas en el mismo "
        "bloque. Semantic mejoró respecto a la corrida previa gracias al tamaño mínimo "
        "de grupo; ya no queda descartado de plano.",
    )
    p(
        doc,
        "Decisión para producción del RAG del gastrobar: sentence-aware por defecto en "
        "consultas de menú/promoción/operación (legibilidad + buen balance); fixed-size "
        "como baseline de recall; semantic como alternativa cuando priorizamos "
        "relevancia de la respuesta sobre cobertura léxica del ground_truth.",
    )

    # ===== 7 =====
    h(doc, "7. Cumplimiento de la rúbrica de Entrega 2")
    table(
        doc,
        ["Requisito", "Evidencia"],
        [
            ["Chunking ×3", "fixed-size, sentence-aware, semantic en embeddings_texto.estrategia_chunking"],
            ["Embeddings texto", "MiniLM multilingüe 384; título concatenado al chunk"],
            ["Vectorización imágenes", "30 imágenes CLIP 512 sobre píxeles"],
            ["SQL clásicas", "outputs/sql_clasicas.json (productos, edad, promos, eventos)"],
            ["Vectoriales", "texto-texto y texto→imagen en outputs/consultas_vectoriales.json"],
            ["Híbridas", "filtro promo/evento/producto + ranking vectorial"],
            ["Pipeline RAG + LLM", "Groq openai/gpt-oss-20b; respuestas en ragas_experimento.json"],
            ["Evaluación", "12 preguntas × 3 estrategias; tabla evaluaciones"],
            ["Informe ≤12 págs.", "Este documento (~10 páginas)"],
        ],
    )

    # ===== 8 =====
    h(doc, "8. Cómo reproducir")
    bullet(doc, "Abrir Docker Desktop (Engine running).")
    bullet(doc, "En la carpeta del proyecto: docker compose up -d")
    bullet(doc, "Abrir http://localhost:8890 — token: bd-relacionales")
    bullet(doc, "Ejecutar notebooks/00_entrega2_pipeline.ipynb (Run All) o python -m app.run_all")
    bullet(doc, "Resultados en outputs/; informe con python -m app.build_informe")
    p(
        doc,
        "Archivos clave: docker-compose.yml, schema.sql, app/, notebooks/, "
        "erd-gastrobar.html, outputs/*.json, E2_Gastrobar_Castillo_Rios.docx/.pdf.",
    )

    h(doc, "9. Limitaciones y trabajo futuro")
    bullet(doc, "Las imágenes del catálogo son material sintético para el experimento; en producción se reemplazan por fotos reales del local.")
    bullet(doc, "Groq free tier tiene techo diario de tokens: ante 429 se usa respuesta extractiva y métricas locales (faithfulness / relevancy / recall separados).")
    bullet(doc, "Semantic chunking fusiona grupos <40 tokens; el umbral 0.80 no se retuneó mirando el test.")
    bullet(doc, "Ampliar el dataset a ≥20 pares pregunta/ground_truth habilitaría nota extra (context precision / answer correctness).")
    bullet(doc, "Medir formalmente p95 de consultas híbridas en carga y documentarlo en un anexo de rendimiento.")

    page_break(doc)

    h(doc, "10. Conclusiones")
    p(
        doc,
        "La Entrega 2 cierra el ciclo iniciado en el diseño conceptual y lógico: el esquema "
        "corregido (RAG ligado al dominio, preguntas con ground_truth, resultados por chunk, "
        "triggers e índices) se ejecutó de punta a punta en Docker. Se demostró que es "
        "posible combinar SQL clásica, búsqueda vectorial multimodal y filtros híbridos "
        "sobre el mismo PostgreSQL con pgvector.",
    )
    p(
        doc,
        "El experimento de chunking aporta una lección clara para el dominio gastrobar: "
        "el recall léxico favorece chunks densos (fixed-size); la relevancia de la "
        "respuesta favorece agrupaciones semánticas con tamaño mínimo; los cortes por "
        "oración equilibran legibilidad y cobertura. Las métricas ya no son idénticas: "
        "cada estrategia muestra un perfil distinto en la tabla evaluaciones.",
    )
    p(
        doc,
        "En síntesis, la Entrega 2 deja un sistema ejecutable que conecta el dominio "
        "gastrobar con recuperación vectorial multimodal (texto + CLIP con escenas "
        "discriminativas), generación RAG e híbridas SQL+vector, y un experimento de "
        "chunking trazable. Recomendación operativa: sentence-aware por defecto; "
        "fixed-size como baseline de recall; semantic viable tras fusionar grupos cortos.",
    )
    p(
        doc,
        "Trabajo siguiente sugerido: fotos reales, dataset de 20+ preguntas, métricas "
        "RAGAS completas (context precision y answer correctness) y un panel simple de "
        "consulta híbrida para demos en clase.",
    )
    p(doc, "Fin del informe — Entrega 2 (objetivo ~10 páginas).", italic=True)

    DOCX.parent.mkdir(exist_ok=True)
    doc.save(DOCX)
    print("Informe:", DOCX)
    return DOCX


if __name__ == "__main__":
    build()
