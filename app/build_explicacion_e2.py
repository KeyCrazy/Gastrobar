# -*- coding: utf-8 -*-
"""PDF explicativo detallado de la Entrega 2 para el equipo."""
from pathlib import Path
import shutil
import win32com.client
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "Explicacion_Entrega2_Gastrobar.docx"
PDF = ROOT / "Explicacion_Entrega2_Gastrobar.pdf"
DL = Path(r"C:\Users\user\Downloads")


def font(run, size=11, bold=False, italic=False, color=None, name="Calibri"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def p(doc, text, bold=False, italic=False, size=11, center=False, after=6):
    para = doc.add_paragraph()
    if center:
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run(text)
    font(run, size=size, bold=bold, italic=italic)
    para.paragraph_format.space_after = Pt(after)
    para.paragraph_format.line_spacing = 1.15
    return para


def h(doc, text, level=1):
    para = doc.add_heading(text, level=level)
    for r in para.runs:
        font(r, size=14 if level == 1 else 12, bold=True)
    return para


def bullet(doc, text, size=11):
    para = doc.add_paragraph(style="List Bullet")
    para.clear()
    run = para.add_run(text)
    font(run, size=size)
    return para


def code(doc, text):
    para = doc.add_paragraph()
    run = para.add_run(text)
    font(run, size=9, name="Consolas")
    para.paragraph_format.space_after = Pt(8)
    return para


def page(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def build():
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(1.6)
        s.bottom_margin = Cm(1.6)
        s.left_margin = Cm(1.8)
        s.right_margin = Cm(1.8)

    p(doc, "Universidad de Caldas — Bases de datos relacionales", bold=True, size=12, center=True)
    p(doc, "EXPLICACIÓN DETALLADA PARA EL EQUIPO", bold=True, size=16, center=True)
    p(doc, "Qué se hizo en la Entrega 2 — Gastrobar RAG híbrido", bold=True, size=13, center=True)
    p(doc, "Donovan Castillo Forero · Juan Jose Rios", size=11, center=True)
    p(
        doc,
        "Este documento no es el informe para el profesor. Es una guía interna para que "
        "ustedes entiendan, sin tecnicismos innecesarios, qué se construyó, para qué sirve "
        "cada archivo y cómo encaja todo.",
        italic=True,
        size=10,
    )

    h(doc, "1. La idea en una frase")
    p(
        doc,
        "Construimos un sistema que guarda los datos del gastrobar en PostgreSQL y, además, "
        "permite hacer preguntas en español. El sistema busca trozos de texto (o imágenes) "
        "parecidos a la pregunta y, si hay cuota del modelo de lenguaje, redacta una respuesta "
        "usando solo ese contexto. Eso se llama RAG: Recuperación Aumentada con Generación.",
    )
    p(
        doc,
        "La Entrega 1 fue el diseño (ERD, tablas, plan). La Entrega 2 es la ejecución: "
        "datos, embeddings, consultas, RAG y evaluación.",
    )

    h(doc, "2. Qué pedía el profesor en Entrega 2")
    bullet(doc, "Ingesta: chunking con 3 estrategias, embeddings de texto, CLIP en imágenes.")
    bullet(doc, "Consultas de prueba: SQL clásicas, vectoriales e híbridas.")
    bullet(doc, "Pipeline RAG con un LLM gratuito.")
    bullet(doc, "Informe final (máx. 12 páginas) con arquitectura, resultados e interpretación.")
    p(
        doc,
        "Además, por la corrección de la Entrega 1 (nota 3.8), el RAG no podía quedar aislado: "
        "documentos e imágenes ligados a productos/eventos/promociones; usuario ligado a "
        "empleado/cliente; preguntas con ground_truth; estrategia en consultas; resultado "
        "ligado al chunk con posición; triggers e índices.",
    )

    h(doc, "3. Arquitectura: las dos “máquinas” Docker")
    p(
        doc,
        "En vez de instalar Postgres y Python a mano, usamos Docker Compose. Eso levanta "
        "dos contenedores que se hablan entre sí:",
    )
    bullet(doc, "gastrobar_e2_db — PostgreSQL 16 + pgvector. Puerto en su PC: 5434.")
    bullet(doc, "gastrobar_e2_jupyter — JupyterLab con Python, MiniLM, CLIP y cliente Groq. Puerto: 8890.")
    p(
        doc,
        "Cómo se define: archivo docker-compose.yml en la raíz del proyecto. "
        "Cómo se enciende: Docker Desktop abierto y, en la carpeta del proyecto, "
        "el comando docker compose up -d.",
    )
    p(
        doc,
        "La primera vez intentamos construir una imagen Jupyter nueva y tardaba mucho por "
        "la red. La solución fue reutilizar la imagen del laboratorio "
        "(lab-pgvector-jupyter:1.0) y la caché de modelos Hugging Face del lab, para no "
        "volver a descargar ~1.6 GB.",
    )

    page(doc)
    h(doc, "4. Mapa de carpetas (dónde está cada cosa)")
    p(doc, "Carpeta raíz del proyecto:", bold=True)
    code(doc, r"C:\Users\user\OneDrive\Desktop\bases de datos\kk")
    bullet(doc, "schema.sql — crea todas las tablas, índices, triggers e índices HNSW.")
    bullet(doc, "docker-compose.yml — define db + jupyter.")
    bullet(doc, ".env — usuario/clave de Postgres, puertos, token Jupyter, clave Groq, modelo LLM.")
    bullet(doc, "erd-gastrobar.html — ERD Chen legible (Entrega 1 corregida).")
    bullet(doc, "E2_Gastrobar_Castillo_Rios.pdf/.docx — informe formal Entrega 2.")
    bullet(doc, "Guion_Expo_E2_Gastrobar_30min.pdf — guion de exposición.")
    bullet(doc, "app/ — código Python del pipeline.")
    bullet(doc, "notebooks/00_entrega2_pipeline.ipynb — demo paso a paso.")
    bullet(doc, "data/imagenes/ — las 30 imágenes generadas para CLIP.")
    bullet(doc, "outputs/ — JSON con resultados de SQL, vectoriales y RAGAS.")
    bullet(doc, "jupyter/ — Dockerfile/requirements (por si se reconstruye la imagen).")

    h(doc, "5. Qué hay dentro de app/ (archivo por archivo)")
    h(doc, "5.1 seed.py — llenar el negocio", 2)
    p(
        doc,
        "Inserta datos de dominio: empleados, clientes (con fecha_nacimiento), productos, "
        "ingredientes, proveedores, relaciones proveedor–producto y proveedor–ingrediente, "
        "eventos, artistas, promociones, usuarios (ligados a empleado o cliente), las 12 "
        "preguntas con ground_truth, y una venta de ejemplo. Si ya hay empleados, no vuelve "
        "a insertar (“Seed ya aplicado”).",
    )
    h(doc, "5.2 corpus.py — los 40 documentos y las 12 preguntas", 2)
    p(
        doc,
        "Aquí está el texto de los 40 documentos (fichas de producto, ingredientes, eventos, "
        "promociones, manuales). Cada uno se estira a unas 200–500 palabras. También define "
        "PREGUNTAS (las 12 fijas) e IMAGES (metadatos de las 30 fotos).",
    )
    h(doc, "5.3 chunking.py — partir textos de 3 formas", 2)
    bullet(doc, "fixed-size: 128 tokens, overlap 32.")
    bullet(doc, "sentence-aware: máximo 5 oraciones, overlap 1.")
    bullet(doc, "semantic: umbral coseno fijo 0.80 (no se retunea mirando métricas).")
    p(doc, "Antes de embeber, se concatena el título: \"[titulo] …texto del chunk…\".")
    h(doc, "5.4 images.py — generar imágenes de prueba", 2)
    p(
        doc,
        "Como no tenían 30 fotos reales del local, el script genera PNG sintéticos con "
        "etiqueta (bandeja, canelazo, etc.). Sirven para demostrar CLIP. En producción se "
        "reemplazarían por fotos reales.",
    )
    h(doc, "5.5 ingest.py — el corazón de la Entrega 2 (vectorización)", 2)
    p(doc, "Hace esto, en orden:", bold=True)
    bullet(doc, "Carga MiniLM (384) y CLIP (512).")
    bullet(doc, "Inserta cada documento en documentos y lo liga a producto/evento/promoción.")
    bullet(doc, "Para cada documento y cada estrategia, crea chunks y los guarda en embeddings_texto con su vector.")
    bullet(doc, "Genera/abre cada imagen, la guarda en imagenes, la liga al dominio, calcula embedding CLIP y lo guarda en embeddings_imagen.")
    p(
        doc,
        "Si ya hay ≥40 documentos, omite (para no duplicar). Por eso en el notebook vieron "
        "“Documentos ya ingestados, se omite”.",
    )
    h(doc, "5.6 queries.py — consultas de prueba", 2)
    bullet(doc, "SQL: productos activos, edades, promos vigentes, stock, eventos con artistas.")
    bullet(doc, "Vectorial texto-texto: pregunta → MiniLM → top chunks.")
    bullet(doc, "Vectorial texto→imagen: pregunta → CLIP texto → top imágenes.")
    bullet(doc, "Híbridas: JOIN a promoción vigente / evento / producto activo + ranking vectorial.")
    p(doc, "Resultados en outputs/sql_clasicas.json y outputs/consultas_vectoriales.json.")
    h(doc, "5.7 rag.py — preguntar y responder", 2)
    p(
        doc,
        "Función rag_answer(pregunta): recupera los k chunks más parecidos, arma un prompt "
        "(“responde solo con el contexto”) y llama a Groq. Si Groq falla (por ejemplo error "
        "429 de cuota), devuelve un fallback extractivo: muestra el contexto recuperado. "
        "Eso es lo que vieron en la demo cuando se acabaron los tokens del día.",
    )
    h(doc, "5.8 evaluate.py — experimento de las 12×3", 2)
    p(
        doc,
        "Lee las 12 preguntas de la tabla. Para cada estrategia (fixed-size, sentence-aware, "
        "semantic): recupera chunks, genera respuesta, calcula métricas, y guarda en "
        "consultas, query_embeddings, resultados y evaluaciones. Exporta "
        "outputs/ragas_experimento.json.",
    )
    p(
        doc,
        "Importante: cuando el “juez” LLM no devolvió JSON válido o había 429, las métricas "
        "numéricas usaron overlap léxico entre ground_truth y el contexto (proxy de "
        "context_recall). Por eso a veces faithfulness/answer_relevancy/context_recall "
        "salen iguales en una misma fila: es el mismo proxy. Aun así permite comparar "
        "estrategias de forma reproducible.",
    )
    h(doc, "5.9 db.py, run_all.py, build_informe.py", 2)
    bullet(doc, "db.py — conexión a Postgres (DATABASE_URL).")
    bullet(doc, "run_all.py — corre seed + ingest + queries + evaluate de un solo tiro.")
    bullet(doc, "build_informe.py — arma el PDF/DOCX formal de Entrega 2 a partir de outputs/.")

    page(doc)
    h(doc, "6. Flujo completo (cómo se conecta todo)")
    p(doc, "1) docker compose up -d → nace la BD vacía y Jupyter.")
    p(doc, "2) Al crear el volumen, Postgres ejecuta schema.sql → quedan todas las tablas.")
    p(doc, "3) seed.py → datos de negocio + 12 preguntas.")
    p(doc, "4) ingest.py → 40 docs + chunks×3 + vectores + 30 imágenes CLIP.")
    p(doc, "5) queries.py → evidencia SQL/vectorial/híbrida.")
    p(doc, "6) evaluate.py → 36 corridas (12×3) y métricas en BD.")
    p(doc, "7) En cualquier momento: rag_answer(\"pregunta libre\") en el notebook.")
    p(doc, "8) build_informe.py → PDF del informe con los números de outputs/.")

    h(doc, "7. Las 12 preguntas fijas (las del experimento)")
    for i, q in enumerate(
        [
            "¿Cuál es el precio de la bandeja paisa y qué incluye?",
            "¿El ajiaco lleva alcohol?",
            "¿Qué alérgeno crítico tienen las empanadas de pipián?",
            "¿A qué temperatura y con qué proveedor llega la trucha?",
            "¿Qué se recomienda comer en el Jueves de trova y qué promoción aplica?",
            "¿A qué hora es la Noche de canelazo y qué bebida está en 2x1?",
            "¿El 2x1 de lunes locos aplica en domicilio y con otras promociones?",
            "¿Qué condiciones tiene el almuerzo ejecutivo de los martes?",
            "¿Quién puede entrar a la zona bar después de las 8 p.m.?",
            "¿Una venta puede hacerse sin cliente registrado y quién la registra?",
            "¿Qué insumos del canelazo sour hay que duplicar el viernes y por qué?",
            "¿El brunch cafetero sirve aguardiente?",
        ],
        start=1,
    ):
        bullet(doc, f"{i}. {q}")
    p(
        doc,
        "Esas viven en la tabla preguntas. El evaluate las usa todas. Ustedes también pueden "
        "copiar cualquiera en rag_answer(\"...\").",
    )

    h(doc, "8. Resultados del experimento (lo que obtuvieron)")
    bullet(doc, "fixed-size ≈ 0.697 (mejor promedio de overlap en este corpus)")
    bullet(doc, "sentence-aware ≈ 0.646 (buena para menús/reglas; recomendada operativamente)")
    bullet(doc, "semantic ≈ 0.373 (chunks demasiado pequeños; peor recall)")
    p(
        doc,
        "Chunks aproximados tras la ingesta final: fixed-size ~100, sentence-aware ~271, "
        "semantic ~1060. Semantic parte mucho y diluye la información.",
    )

    h(doc, "9. Cómo entrar y probar (resumen práctico)")
    bullet(doc, "Docker Desktop → Engine running.")
    bullet(doc, "PowerShell en la carpeta kk: docker compose up -d")
    bullet(doc, "Navegador: http://localhost:8890  token: bd-relacionales")
    bullet(doc, "Abrir notebooks/00_entrega2_pipeline.ipynb")
    bullet(doc, "Run All Cells (la primera vez larga; luego seed/ingest se omiten)")
    bullet(doc, "Para pregunta nueva: celda nueva + rag_answer + Shift+Enter")
    p(
        doc,
        "Si sale Error 429 de Groq: no está roto el sistema. Se acabó la cuota diaria del "
        "LLM gratis. La búsqueda semántica sigue; solo falla (o cae a extractivo) la "
        "generación bonita del modelo. Al día siguiente suele resetearse.",
    )

    page(doc)
    h(doc, "10. Problemas que aparecieron y cómo se resolvieron")
    bullet(
        doc,
        "Build de Jupyter lentísimo (~150 KB/s): se canceló y se reutilizó la imagen del laboratorio.",
    )
    bullet(
        doc,
        "Modelo llama-3.3-70b-versatile ya no existía en Groq: se cambió a openai/gpt-oss-20b en .env.",
    )
    bullet(
        doc,
        "modelo_eval VARCHAR(100) se desbordaba con mensajes de error largos: se truncó a 100 caracteres.",
    )
    bullet(
        doc,
        "Corpus con el mismo relleno en todos los docs hacía mala recuperación: se cambió el padding "
        "para que cada documento se autoexpanda con sus propias oraciones.",
    )
    bullet(
        doc,
        "Cuota diaria Groq 429: el código ya tiene fallback extractivo; la demo igual muestra chunks correctos.",
    )

    h(doc, "11. Qué entregar / qué mostrar al profesor")
    bullet(doc, "Informe: E2_Gastrobar_Castillo_Rios.pdf")
    bullet(doc, "Código + schema + docker-compose en el repo/carpeta")
    bullet(doc, "Demo en vivo: Jupyter + una pregunta rag_answer")
    bullet(doc, "Evidencia: outputs/*.json y tablas consultas/evaluaciones en Postgres")
    bullet(doc, "Opcional: guion de expo Guion_Expo_E2_Gastrobar_30min.pdf")

    h(doc, "12. Qué hace cada celda del notebook (una por una)")
    p(
        doc,
        "El archivo notebooks/00_entrega2_pipeline.ipynb es la “pantalla de demo”. "
        "No es magia: cada celda llama a una función de app/.",
    )
    bullet(doc, "Celda import sys / Path: agrega la carpeta padre al path de Python para poder hacer from app... import ...")
    bullet(doc, "Celda seed(): llama app.seed.seed. Llena el dominio si está vacío.")
    bullet(doc, "Celda ingest(): llama app.ingest.ingest. Crea documentos, chunks, vectores e imágenes.")
    bullet(doc, "Celda run_sql() + run_vectoriales(): imprime tablas SQL y rankings vectoriales/híbridos; guarda JSON en outputs/.")
    bullet(doc, "Celda evaluate(): corre las 12 preguntas × 3 estrategias; imprime resumen; guarda ragas_experimento.json.")
    bullet(doc, "Celda rag_answer(...): demo de una sola pregunta (zona bar). Aquí prueban lo que quieran cambiando el texto.")
    p(
        doc,
        "Si reejecutan todo y seed/ingest dicen “ya aplicado / se omite”, está bien: la base "
        "ya tiene datos. No hace falta borrar nada para una expo.",
    )

    page(doc)
    h(doc, "13. Anatomía de una pregunta (qué pasa por dentro)")
    p(doc, "Cuando escriben rag_answer(\"¿Cuál es el precio de la bandeja paisa...?\"):", bold=True)
    p(doc, "Paso A — Embedding de la pregunta. MiniLM convierte esa frase en un vector de 384 números.")
    p(
        doc,
        "Paso B — Búsqueda en Postgres. Se compara ese vector con todos los de embeddings_texto "
        "de una estrategia (por defecto sentence-aware) usando distancia coseno (operador <=>). "
        "Se toman los k más cercanos (en evaluate usamos k=6; en rag_answer suele ser 4).",
    )
    p(
        doc,
        "Paso C — Contexto. Se juntan los chunk_texto recuperados. Ahí debería aparecer la "
        "ficha de bandeja paisa con el precio 38000.",
    )
    p(
        doc,
        "Paso D — Generación. Se manda un prompt a Groq: “responde solo con el contexto”. "
        "El modelo (openai/gpt-oss-20b) redacta la respuesta. Si Groq responde 429, "
        "rag.py no se cae: imprime el contexto extractivo.",
    )
    p(
        doc,
        "En evaluate, además, se inserta una fila en consultas (con estrategia_chunking), "
        "el vector de la pregunta en query_embeddings, cada chunk en resultados con posición "
        "y score, y las métricas en evaluaciones.",
    )

    h(doc, "14. Qué es una consulta híbrida (ejemplo concreto)")
    p(
        doc,
        "Ejemplo: “2x1 de hamburguesa los lunes”. Primero se hace JOIN de embeddings_texto "
        "con documento_promocion y promocion, exigiendo que la fecha de hoy esté entre "
        "fecha_inicio y fecha_fin. Solo sobre ese subconjunto se ordena por similitud. "
        "Por eso gana “Lunes locos” y no un texto viejo o irrelevante. "
        "Igual con eventos (documento_evento) o productos activos (documento_producto + estado).",
    )
    p(
        doc,
        "Eso es exactamente lo que el profesor pedía al decir que el RAG no podía quedar "
        "desconectado del dominio.",
    )

    h(doc, "15. Tablas que más les importan en la BD")
    bullet(doc, "producto, cliente, venta, promocion, evento… — negocio clásico.")
    bullet(doc, "documentos — textos fuente del RAG.")
    bullet(doc, "documento_producto / documento_evento / documento_promocion — puentes híbridos.")
    bullet(doc, "imagenes + imagen_* — lo mismo para fotos.")
    bullet(doc, "embeddings_texto — chunks + vector 384 + estrategia_chunking.")
    bullet(doc, "embeddings_imagen — vector 512 CLIP.")
    bullet(doc, "preguntas — las 12 fijas + ground_truth.")
    bullet(doc, "consultas — cada pregunta hecha en el experimento (guarda estrategia).")
    bullet(doc, "resultados — qué chunk/imagen salió, en qué posición, con qué score.")
    bullet(doc, "evaluaciones — faithfulness / answer_relevancy / context_recall por consulta.")
    bullet(doc, "usuarios — roles; el evaluate usa el usuario auditor.")

    h(doc, "16. Diferencia entre pregunta libre y las 12 fijas")
    p(
        doc,
        "Pregunta libre: cualquier cosa del gastrobar, en una celda con rag_answer. Sirve "
        "para demo y para explorar. No necesariamente queda guardada en evaluaciones.",
    )
    p(
        doc,
        "Las 12 fijas: están en la tabla preguntas con ground_truth. El evaluate las usa "
        "todas, tres veces (una por estrategia), para el experimento comparable. Esas son "
        "las del informe y las del guion de exposición.",
    )

    h(doc, "17. Qué significan los scores que vieron")
    bullet(doc, "score ~0.54 en bandeja paisa: similitud coseno entre pregunta y chunk (1 - distancia). Más alto = más parecido.")
    bullet(doc, "En híbrida Lunes locos ~0.74: muy buen match dentro del filtro de promos vigentes.")
    bullet(doc, "Resumen 0.697 / 0.646 / 0.373: promedio del proxy de context_recall por estrategia.")
    p(
        doc,
        "No confundan score de similitud (por consulta) con la métrica agregada del "
        "experimento (promedio sobre 12 preguntas).",
    )

    page(doc)
    h(doc, "18. Cómo volver a dejar todo listo el día de la expo")
    p(doc, "Checklist matutino:", bold=True)
    bullet(doc, "Abrir Docker Desktop y esperar Engine running.")
    bullet(doc, "PowerShell: cd a la carpeta kk")
    code(doc, "docker compose up -d")
    bullet(doc, "Esperar ~15–30 s.")
    bullet(doc, "Abrir http://localhost:8890 — token bd-relacionales")
    bullet(doc, "Abrir el notebook; si hace falta Run All una vez.")
    bullet(doc, "Probar UNA pregunta de bandeja paisa antes de entrar al salón.")
    bullet(doc, "Tener el Explorador abierto en kk y el PDF E2 a mano.")
    p(
        doc,
        "Si Jupyter no carga: docker compose ps y verificar que gastrobar_e2_db y "
        "gastrobar_e2_jupyter estén Up. Si el db no está healthy, esperen un poco más.",
    )

    h(doc, "19. Glosario rápido (para no trabarse)")
    bullet(doc, "Embedding: lista de números que representa el significado de un texto o imagen.")
    bullet(doc, "Chunk: fragmento de un documento.")
    bullet(doc, "Chunking: forma de cortar el documento.")
    bullet(doc, "pgvector: extensión de Postgres para guardar y buscar vectores.")
    bullet(doc, "Híbrida: filtro SQL + ranking vectorial.")
    bullet(doc, "Ground truth: respuesta esperada para medir si el contexto recuperado sirve.")
    bullet(doc, "RAGAS: marco de métricas para RAG (faithfulness, answer relevancy, context recall).")
    bullet(doc, "HNSW: tipo de índice para búsqueda aproximada de vecinos cercanos en vectores.")
    bullet(doc, "LLM: modelo de lenguaje (aquí Groq) que escribe la respuesta final.")
    bullet(doc, "Fallback extractivo: mostrar el contexto cuando el LLM no responde.")

    h(doc, "20. Conclusión para ustedes")
    p(
        doc,
        "No “tienen solo un PDF”. Tienen un sistema ejecutable: base de datos del gastrobar, "
        "corpus vectorizado, tres estrategias de chunking comparadas, consultas híbridas y "
        "un notebook donde se hacen preguntas. La Entrega 2 es eso.",
    )
    p(
        doc,
        "Si leen este documento una vez con calma, abren la carpeta app/ señalando cada "
        "archivo, y practican entrar a Jupyter + una pregunta, ya pueden explicar la entrega "
        "sin depender de memorizar el guion palabra por palabra.",
    )
    p(doc, "Fin de la explicación interna para el equipo.", italic=True, center=True)

    doc.save(DOCX)
    print("DOCX", DOCX)
    return DOCX


def export_pdf():
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    d = word.Documents.Open(str(DOCX))
    d.SaveAs(str(PDF), FileFormat=17)
    pages = d.ComputeStatistics(2)
    d.Close()
    word.Quit()
    for src in (DOCX, PDF):
        try:
            shutil.copy(src, DL / src.name)
        except PermissionError:
            shutil.copy(src, DL / f"{src.stem}_equipo{src.suffix}")
    print("pages", pages)
    print("PDF", PDF)


if __name__ == "__main__":
    build()
    export_pdf()
