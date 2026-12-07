# -*- coding: utf-8 -*-
"""Guion literal Entrega 2 — diálogo exacto A/B, 30 minutos."""
from pathlib import Path
import win32com.client
import shutil

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "Guion_Expo_E2_Gastrobar_30min.docx"
PDF = ROOT / "Guion_Expo_E2_Gastrobar_30min.pdf"
DL = Path(r"C:\Users\user\Downloads")


def font(run, size=11, bold=False, italic=False, color=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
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


def show(doc, text):
    para = doc.add_paragraph()
    r = para.add_run("MOSTRAR EN PANTALLA: ")
    font(r, size=10, bold=True, color=RGBColor(0, 100, 0))
    r2 = para.add_run(text)
    font(r2, size=10, italic=True, color=RGBColor(0, 90, 0))
    para.paragraph_format.space_before = Pt(6)
    para.paragraph_format.space_after = Pt(4)
    return para


def do(doc, text):
    para = doc.add_paragraph()
    r = para.add_run("HACER: ")
    font(r, size=10, bold=True, color=RGBColor(140, 60, 0))
    r2 = para.add_run(text)
    font(r2, size=10, italic=True, color=RGBColor(120, 50, 0))
    para.paragraph_format.space_after = Pt(4)
    return para


def say(doc, who, text):
    para = doc.add_paragraph()
    color = RGBColor(20, 60, 120) if who == "A" else RGBColor(120, 40, 20)
    r1 = para.add_run(f"{who}: ")
    font(r1, size=11, bold=True, color=color)
    r2 = para.add_run(text)
    font(r2, size=11)
    para.paragraph_format.space_after = Pt(8)
    para.paragraph_format.line_spacing = 1.2
    return para


def note(doc, text):
    para = doc.add_paragraph()
    r = para.add_run("NOTA PARA USTEDES (no leer en voz alta): ")
    font(r, size=9, bold=True, color=RGBColor(90, 90, 90))
    r2 = para.add_run(text)
    font(r2, size=9, italic=True, color=RGBColor(90, 90, 90))
    para.paragraph_format.space_after = Pt(8)
    return para


def code(doc, text):
    para = doc.add_paragraph()
    r = para.add_run(text)
    font(r, size=9)
    r.font.name = "Consolas"
    para.paragraph_format.space_after = Pt(8)
    return para


def page(doc):
    para = doc.add_paragraph()
    para.add_run().add_break(WD_BREAK.PAGE)


def build():
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(1.5)
        s.bottom_margin = Cm(1.5)
        s.left_margin = Cm(1.8)
        s.right_margin = Cm(1.8)

    p(doc, "Universidad de Caldas — Bases de datos relacionales", bold=True, size=12, center=True)
    p(doc, "GUION LITERAL DE EXPOSICIÓN (30 MINUTOS)", bold=True, size=16, center=True)
    p(doc, "Entrega 2 — Gastrobar RAG híbrido", bold=True, size=13, center=True)
    p(doc, "Persona A y Persona B — diálogo exacto + qué mostrar", size=11, center=True)
    p(doc, "Lean esto en voz alta. Las líneas A: y B: se dicen textual. Las de MOSTRAR/HACER son acciones.", italic=True, size=10)

    note(
        doc,
        "Antes de la expo: 1) Docker Desktop abierto (Engine running). "
        "2) En PowerShell, carpeta del proyecto: docker compose up -d. "
        "3) Navegador listo en http://localhost:8890 con token bd-relacionales. "
        "4) Notebook 00_entrega2_pipeline.ipynb ya abierto. "
        "5) Explorador de Windows abierto en la carpeta kk. "
        "Decidan quién es A y quién es B y practiquen una vez leyendo el guion.",
    )

    h(doc, "Mapa de los 30 minutos")
    p(doc, "0–3 min A apertura  ·  3–8 min B qué construimos  ·  8–12 min A archivos  ·  12–16 min B entrar a Jupyter")
    p(doc, "16–21 min A demo SQL/vectorial  ·  21–26 min B 12 preguntas + crear pregunta  ·  26–29 min A demo en vivo  ·  29–30 min B cierre")

    # ========== BLOQUE 1 ==========
    page(doc)
    h(doc, "MINUTO 0–3 — Apertura (Persona A habla)")
    show(doc, "Pueden proyectar el título: “Gastrobar — Entrega 2: Procesamiento, RAG y Evaluación”.")
    say(
        doc,
        "A",
        "Buenos días / buenas tardes, profesor y compañeros. Somos Donovan Castillo Forero y Juan José Ríos. "
        "Nuestro proyecto se llama Gastrobar: un sistema híbrido relacional-vectorial para RAG, "
        "pensado para un gastrobar real en Manizales.",
    )
    say(
        doc,
        "A",
        "Para que quede claro desde el inicio: un sistema RAG significa Recuperación Aumentada "
        "con Generación. Nosotros no inventamos respuestas de la nada. Primero buscamos en la "
        "base de datos trozos de texto o imágenes parecidos a la pregunta, y después —si hay "
        "cuota del modelo de lenguaje— generamos una respuesta apoyada en ese contexto.",
    )
    say(
        doc,
        "A",
        "En la Entrega 1 entregamos el diseño: el universo del discurso, el diagrama entidad-relación, "
        "el modelo lógico en tercera forma normal, el schema.sql y el plan de chunking. "
        "El profesor nos corrigió sobre todo una cosa: el módulo RAG no podía quedar aislado del "
        "negocio. Había que conectar documentos e imágenes con productos, eventos y promociones, "
        "y registrar estrategia, chunk recuperado y ground truth.",
    )
    say(
        doc,
        "A",
        "Hoy, en la Entrega 2, ya no hablamos solo de diseño: vamos a mostrar el sistema corriendo. "
        "Vamos a enseñar dónde están los archivos, cómo se entra a la interfaz, cómo se hacen "
        "consultas SQL, vectoriales e híbridas, cuáles son las doce preguntas fijas del experimento, "
        "y cómo cualquiera puede escribir una pregunta nueva en el notebook. Empieza mi compañero "
        "explicando qué piezas tenemos armadas.",
    )

    # ========== BLOQUE 2 ==========
    h(doc, "MINUTO 3–8 — Qué hicimos realmente (Persona B habla)")
    show(doc, "Docker Desktop con Engine running, o una hoja/diapositiva con: Postgres + Jupyter + MiniLM + CLIP + Groq.")
    say(
        doc,
        "B",
        "Gracias. Voy a explicar, en palabras simples, qué hay detrás de esta entrega, porque "
        "si no se entiende la arquitectura, la demo se ve como magia.",
    )
    say(
        doc,
        "B",
        "Tenemos dos contenedores Docker. El primero es una base de datos PostgreSQL con la "
        "extensión pgvector. Escucha en el puerto 5434 de nuestro computador. Ahí están las "
        "tablas del gastrobar: empleados, clientes, productos, ingredientes, ventas, compras, "
        "eventos, promociones… y también las tablas del RAG: documentos, imágenes, embeddings, "
        "preguntas, consultas, resultados y evaluaciones.",
    )
    say(
        doc,
        "B",
        "El segundo contenedor es JupyterLab, en la dirección http://localhost:8890. "
        "Esa es “la página” donde trabajamos. Ahí corremos Python. Usamos un modelo llamado "
        "paraphrase-multilingual-MiniLM para convertir texto en vectores de 384 números. "
        "Usamos CLIP para convertir imágenes en vectores de 512 números. Y usamos Groq como "
        "LLM gratuito para generar la respuesta final en lenguaje natural.",
    )
    say(
        doc,
        "B",
        "¿Qué significa chunking? Significa partir cada documento largo en fragmentos. "
        "Probamos tres formas: fixed-size, que corta por cantidad de tokens; sentence-aware, "
        "que respeta oraciones; y semantic, que agrupa por similitud. Cada fragmento se "
        "guarda en embeddings_texto con una columna estrategia_chunking, para poder comparar.",
    )
    say(
        doc,
        "B",
        "También vectorizamos treinta imágenes. CLIP no lee la ruta del archivo: lee los "
        "píxeles. Y lo más importante de la corrección del profesor: cada documento puede "
        "ligarse a un producto, un evento o una promoción. Por eso podemos hacer consultas "
        "híbridas: primero filtramos con SQL —por ejemplo promociones vigentes— y después "
        "ordenamos por similitud semántica.",
    )
    say(
        doc,
        "B",
        "En números: cargamos unos quince productos, ingredientes, eventos, promociones, "
        "cuarenta documentos de texto, treinta imágenes y doce preguntas de evaluación con "
        "respuesta esperada o ground truth. Con eso ya se puede demostrar la entrega. "
        "Ahora mi compañero muestra dónde está todo en el disco.",
    )

    # ========== BLOQUE 3 ==========
    page(doc)
    h(doc, "MINUTO 8–12 — Dónde están los documentos (Persona A habla)")
    do(doc, "Abrir el Explorador de Windows en: C:\\Users\\user\\OneDrive\\Desktop\\bases de datos\\kk")
    show(doc, "Carpeta kk con schema.sql, E2_….pdf, docker-compose.yml, app/, notebooks/, outputs/")
    say(
        doc,
        "A",
        "Esta es la carpeta del proyecto. Si el profesor pregunta “¿dónde está la entrega?”, "
        "la respuesta es aquí. Voy a señalar archivo por archivo.",
    )
    say(
        doc,
        "A",
        "Primero: schema.sql. Este archivo crea todas las tablas, índices, triggers de totales "
        "y stock, e índices HNSW para búsqueda vectorial. Es la fuente de verdad del modelo.",
    )
    say(
        doc,
        "A",
        "Segundo: E2_Gastrobar_Castillo_Rios.pdf. Ese es el informe formal de la Entrega 2, "
        "de unas once páginas: arquitectura, ingesta, consultas, experimento y conclusiones. "
        "También está el Word por si hay que editar.",
    )
    say(
        doc,
        "A",
        "Tercero: docker-compose.yml. Ese archivo dice cómo levantar la base y Jupyter. "
        "Sin Docker no hay demo.",
    )
    do(doc, "Abrir la carpeta app/ y señalar seed.py, ingest.py, queries.py, rag.py, evaluate.py")
    say(
        doc,
        "A",
        "Dentro de app está el código: seed carga datos de dominio; ingest parte documentos y "
        "crea embeddings; queries hace SQL y búsquedas vectoriales; rag arma la respuesta; "
        "evaluate corre las doce preguntas con las tres estrategias y guarda métricas.",
    )
    do(doc, "Abrir notebooks/ y outputs/")
    say(
        doc,
        "A",
        "En notebooks está 00_entrega2_pipeline.ipynb, que es lo que proyectamos en la demo. "
        "En outputs quedan los resultados en JSON: sql_clasicas, consultas_vectoriales y "
        "ragas_experimento. Si la demo en vivo falla, igual tenemos evidencia guardada. "
        "Ahora B va a mostrar cómo se entra a la página.",
    )

    # ========== BLOQUE 4 ==========
    h(doc, "MINUTO 12–16 — Cómo entrar a la página Jupyter (Persona B habla)")
    do(doc, "Abrir Chrome/Edge → escribir exactamente http://localhost:8890 → si pide token: bd-relacionales")
    show(doc, "JupyterLab con el explorador a la izquierda")
    say(
        doc,
        "B",
        "Esta pantalla es JupyterLab. No es una página web pública de internet: es un "
        "laboratorio que corre en nuestro Docker. La dirección es localhost puerto 8890. "
        "El token de acceso es bd-relacionales.",
    )
    do(doc, "Clic en notebooks → doble clic en 00_entrega2_pipeline.ipynb")
    say(
        doc,
        "B",
        "Abrimos el notebook de la entrega. Arriba debe decir Python 3. El notebook es una "
        "secuencia de celdas. Cada celda hace un paso del pipeline.",
    )
    say(
        doc,
        "B",
        "La primera celda solo configura la ruta para importar el paquete app. "
        "La segunda ejecuta seed: si ya hay datos, imprime “Seed ya aplicado, se omite”. "
        "La tercera es ingest: carga modelos y, si los documentos ya están, también se omite. "
        "Eso no es un error: significa que la base ya tiene los cuarenta documentos y los embeddings.",
    )
    say(
        doc,
        "B",
        "Después vienen queries: ahí salen productos, edades, promociones, eventos, y también "
        "las búsquedas vectoriales e híbridas. Luego evaluate compara las tres estrategias. "
        "Y al final hay un ejemplo de pregunta con rag_answer. "
        "Para correr todo se usa el menú Run y la opción Run All Cells. "
        "En la exposición normalmente no lo volvemos a correr completo porque tarda; "
        "mostramos salidas ya ejecutadas y hacemos una pregunta en vivo. "
        "Sigue A con la demo de resultados.",
    )

    # ========== BLOQUE 5 ==========
    page(doc)
    h(doc, "MINUTO 16–21 — Demo SQL, vectorial e híbrida (Persona A habla)")
    do(doc, "En el notebook, hacer scroll hasta la salida de run_sql / run_vectoriales (celdas ya ejecutadas)")
    show(doc, "Bloque de productos activos, clientes, promociones, eventos")
    say(
        doc,
        "A",
        "Empezamos por SQL clásica. Aquí la base responde preguntas estructuradas. "
        "Por ejemplo: listar productos activos. Vemos bandeja paisa a treinta y ocho mil, "
        "ajiaco a veintiocho mil, aguardiente a ocho mil el shot, y así sucesivamente.",
    )
    say(
        doc,
        "A",
        "También consultamos clientes con su fecha de nacimiento y edad. Eso importa porque "
        "la zona bar, después de las ocho de la noche, es solo para mayores de dieciocho. "
        "El modelo guarda fecha_nacimiento justamente por esa regla de negocio que el profesor señaló.",
    )
    say(
        doc,
        "A",
        "Más abajo: promociones vigentes y eventos con artistas. Por ejemplo jueves de trova "
        "con Los Cuerdas del Cable. Hasta aquí es una base relacional normal.",
    )
    show(doc, "Salida texto_texto con chunk de Bandeja paisa y score ~0.54")
    say(
        doc,
        "A",
        "Ahora lo vectorial texto-texto. El sistema embebe la pregunta “precio de la bandeja "
        "paisa” y busca el fragmento más parecido. El primer resultado es la ficha de la "
        "bandeja paisa caldense, y en el chunk aparece el precio de treinta y ocho mil pesos. "
        "Eso demuestra que la búsqueda semántica encuentra el documento correcto.",
    )
    show(doc, "Salida hibrida_promo_vigente con Lunes locos y scores ~0.74")
    say(
        doc,
        "A",
        "Y esto es una consulta híbrida. Preguntamos por el dos por uno de hamburguesa. "
        "Primero filtramos solo promociones vigentes con SQL, y después ordenamos por "
        "similitud. El top es “Lunes locos 2x1 en hamburguesa”, con score alrededor de "
        "cero punto setenta y cuatro. Si la promoción no estuviera vigente, no aparecería "
        "aunque el texto se pareciera. Esa es la diferencia entre un RAG aislado y un "
        "sistema híbrido conectado al dominio. "
        "Ahora B presenta las doce preguntas del experimento.",
    )

    # ========== BLOQUE 6 ==========
    h(doc, "MINUTO 21–26 — Las 12 preguntas fijas y cómo crear una nueva (Persona B)")
    show(doc, "Proyectar esta lista o leerla despacio desde el guion / informe")
    say(
        doc,
        "B",
        "Para evaluar el chunking no usamos preguntas al azar en el momento del experimento. "
        "Definimos doce preguntas fijas, cada una con una respuesta esperada llamada ground truth. "
        "Están guardadas en la tabla preguntas. Las leo completas porque son parte de la entrega.",
    )
    say(doc, "B", "Uno, producto: ¿Cuál es el precio de la bandeja paisa y qué incluye?")
    say(doc, "B", "Dos, producto: ¿El ajiaco lleva alcohol?")
    say(doc, "B", "Tres, ingrediente: ¿Qué alérgeno crítico tienen las empanadas de pipián?")
    say(doc, "B", "Cuatro, ingrediente: ¿A qué temperatura y con qué proveedor llega la trucha?")
    say(doc, "B", "Cinco, evento: ¿Qué se recomienda comer en el Jueves de trova y qué promoción aplica?")
    say(doc, "B", "Seis, evento: ¿A qué hora es la Noche de canelazo y qué bebida está en dos por uno?")
    say(doc, "B", "Siete, promoción: ¿El dos por uno de lunes locos aplica en domicilio y con otras promociones?")
    say(doc, "B", "Ocho, promoción: ¿Qué condiciones tiene el almuerzo ejecutivo de los martes?")
    say(doc, "B", "Nueve, operación: ¿Quién puede entrar a la zona bar después de las ocho p.m.?")
    say(doc, "B", "Diez, operación: ¿Una venta puede hacerse sin cliente registrado y quién la registra?")
    say(doc, "B", "Once, mixta: ¿Qué insumos del canelazo sour hay que duplicar el viernes y por qué?")
    say(doc, "B", "Doce, mixta: ¿El brunch cafetero sirve aguardiente?")
    say(
        doc,
        "B",
        "Cada una de esas doce se corre tres veces: con fixed-size, sentence-aware y semantic. "
        "Son treinta y seis consultas. En nuestro resultado agregado, fixed-size quedó cerca "
        "de cero punto setenta, sentence-aware cero punto sesenta y cinco, y semantic cero "
        "punto treinta y siete. Semantic parte demasiado fino y pierde contexto.",
    )
    do(doc, "Bajar al final del notebook y señalar “Click to add a cell” o el botón +")
    say(
        doc,
        "B",
        "Además de las fijas, podemos crear una pregunta libre en la página. "
        "Se hace así: al final del notebook damos clic donde dice Click to add a cell, "
        "o en el botón más. Pegamos este código, cambiamos solo el texto de la pregunta, "
        "y ejecutamos con Shift Enter.",
    )
    code(
        doc,
        'from app.rag import rag_answer\n'
        'ans, ctx = rag_answer("AQUÍ VA LA PREGUNTA")\n'
        'print(ans)\n'
        'print("---")\n'
        'for r in ctx[:3]:\n'
        '    print(round(float(r["score"]), 3), r["titulo"])',
    )
    say(
        doc,
        "B",
        "Eso es crear una pregunta nueva. No hay que recompilar nada. "
        "La pregunta puede ser libre, del dominio del gastrobar, o puede ser una de las doce. "
        "Mi compañero va a hacerlo ahora en vivo.",
    )

    # ========== BLOQUE 7 ==========
    page(doc)
    h(doc, "MINUTO 26–29 — Demo en vivo de una pregunta (Persona A)")
    do(
        doc,
        "Crear celda nueva, pegar el código con la pregunta de la bandeja paisa, Shift+Enter. "
        "Si ya está hecha, volver a ejecutarla.",
    )
    say(
        doc,
        "A",
        "Voy a crear la celda en vivo. Pregunto: ¿Cuál es el precio de la bandeja paisa y qué incluye?",
    )
    code(
        doc,
        'from app.rag import rag_answer\n'
        'ans, ctx = rag_answer("¿Cuál es el precio de la bandeja paisa y qué incluye?")\n'
        'print(ans)\n'
        'print("---")\n'
        'for r in ctx[:3]:\n'
        '    print(round(float(r["score"]), 3), r["titulo"])',
    )
    say(
        doc,
        "A",
        "Ejecuto con Shift Enter. Mientras carga el modelo, esperamos unos segundos.",
    )
    note(
        doc,
        "Si aparece 429 de Groq, lean el párrafo de contingencia. Si sale respuesta normal del LLM, lean el de éxito.",
    )
    say(
        doc,
        "A",
        "CONTINGENCIA SI SALE 429: Como ven, Groq nos indica que se alcanzó el límite diario "
        "del plan gratuito. Eso afecta solo la generación con el LLM. La recuperación sí "
        "funcionó: el primer documento es la ficha de bandeja paisa caldense, con score "
        "alrededor de cero punto cincuenta y cuatro, y en el contexto aparece el precio "
        "de treinta y ocho mil pesos. O sea, el corazón del RAG —buscar el fragmento "
        "correcto— está operativo.",
    )
    say(
        doc,
        "A",
        "SI SALE RESPUESTA DEL LLM: Aquí el modelo responde con el precio y lo que incluye "
        "el plato, apoyado en el chunk recuperado. Abajo confirmamos el ranking: primero "
        "la ficha de bandeja paisa. Eso cierra la demo funcional.",
    )
    say(
        doc,
        "A",
        "Si hubiera unos treinta segundos más, haríamos una segunda pregunta, por ejemplo "
        "si el brunch sirve aguardiente, cuya respuesta correcta es no. Por tiempo, le paso "
        "el cierre a mi compañero.",
    )

    # ========== BLOQUE 8 ==========
    h(doc, "MINUTO 29–30 — Cierre y preguntas (Persona B)")
    show(doc, "Diapositiva final o el resumen de métricas del notebook")
    say(
        doc,
        "B",
        "Para cerrar: en la Entrega 2 implementamos e hicimos demostrable un sistema híbrido "
        "relacional-vectorial. Hay datos de dominio, cuarenta documentos, treinta imágenes, "
        "tres estrategias de chunking, consultas SQL, vectoriales e híbridas, pipeline RAG "
        "y evaluación con doce preguntas fijas y ground truth, todo registrado en PostgreSQL.",
    )
    say(
        doc,
        "B",
        "Nuestra recomendación práctica para el asistente del gastrobar es usar sentence-aware "
        "como estrategia principal, fixed-size como línea base, y evitar semantic con umbral "
        "cero punto ochenta sobre fichas cortas. El informe PDF documenta arquitectura y "
        "resultados. Muchas gracias. ¿Tienen preguntas?",
    )

    # ========== ANEXOS ==========
    page(doc)
    h(doc, "Anexo 1 — Respuestas cortas si el profesor pregunta")
    say(
        doc,
        "A o B",
        "¿Por qué híbrido? Porque combinamos filtros SQL del negocio con similitud vectorial.",
    )
    say(
        doc,
        "A o B",
        "¿Dónde está el ground truth? En la tabla preguntas, campo ground_truth.",
    )
    say(
        doc,
        "A o B",
        "¿Dónde se guarda la estrategia? En consultas.estrategia_chunking y en cada fila de embeddings_texto.",
    )
    say(
        doc,
        "A o B",
        "¿El resultado apunta al documento o al chunk? Al chunk: resultados.id_embedding, con posición.",
    )
    say(
        doc,
        "A o B",
        "¿Cómo entro otra vez mañana? Docker Desktop encendido, docker compose up -d, "
        "http://localhost:8890, token bd-relacionales.",
    )
    say(
        doc,
        "A o B",
        "¿Qué entregamos en PDF? El informe E2_Gastrobar_Castillo_Rios.pdf y este guion si lo piden.",
    )

    h(doc, "Anexo 2 — Frases prohibidas / evitar")
    p(doc, "No digan: “esto lo hizo la IA y no sabemos”. Digan: “implementamos un pipeline en Docker con pgvector y Jupyter”.")
    p(doc, "No digan: “el error 429 es que está dañado”. Digan: “es límite diario del LLM gratuito; la recuperación vectorial sigue funcionando”.")
    p(doc, "No digan: “hay que volver a entrenar el modelo”. Digan: “embebemos el corpus una vez y luego solo consultamos”.")

    h(doc, "Anexo 3 — Ensayo recomendado (15 minutos el día anterior)")
    p(doc, "1. A lee en voz alta el bloque 0–3 y 8–12.")
    p(doc, "2. B lee 3–8 y 12–16.")
    p(doc, "3. Juntos abren Jupyter y practican crear la celda de la bandeja paisa una vez.")
    p(doc, "4. Cronometren: si se pasan, recorten la lectura lenta de las 12 preguntas a “están en pantalla” y lean solo 4 ejemplos.")
    p(doc, "5. Acuerden señales: si A se traba, B salva con la frase del Anexo 1.")

    p(doc, "Fin del guion literal — practicar leyendo en voz alta, no solo repasando títulos.", italic=True, center=True)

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
        shutil.copy(src, DL / Path(src).name)
    print("PDF pages", pages)
    print("Downloads", DL / PDF.name)


if __name__ == "__main__":
    build()
    export_pdf()
