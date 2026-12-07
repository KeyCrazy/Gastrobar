-- ============================================================================
-- PROYECTO: Gastrobar - Sistema Híbrido Relacional-Vectorial para RAG
-- ARCHIVO: schema.sql (versión corregida según revisión del profesor)
-- ENTORNO: PostgreSQL + pgvector
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================================
-- 1. DOMINIO GASTROBAR: PERSONAL Y CLIENTES
-- ============================================================================

CREATE TABLE empleado (
    id_empleado SERIAL PRIMARY KEY,
    tipo_documento VARCHAR(20) NOT NULL,
    numero_documento VARCHAR(50) NOT NULL,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    telefono VARCHAR(30),
    cargo VARCHAR(50) NOT NULL,
    fecha_contratacion DATE NOT NULL DEFAULT CURRENT_DATE,
    salario_base NUMERIC(12,2) NOT NULL CHECK (salario_base >= 0),
    CONSTRAINT uq_empleado_doc UNIQUE (tipo_documento, numero_documento)
);

CREATE TABLE asistencia (
    id_asistencia SERIAL PRIMARY KEY,
    id_empleado INT NOT NULL REFERENCES empleado(id_empleado) ON DELETE CASCADE,
    fecha DATE NOT NULL DEFAULT CURRENT_DATE,
    hora_entrada TIME NOT NULL,
    hora_salida TIME
);

CREATE TABLE nomina (
    id_nomina SERIAL PRIMARY KEY,
    id_empleado INT NOT NULL REFERENCES empleado(id_empleado) ON DELETE CASCADE,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    salario_base NUMERIC(12,2) NOT NULL CHECK (salario_base >= 0),
    horas_trabajadas NUMERIC(6,2) NOT NULL DEFAULT 0 CHECK (horas_trabajadas >= 0),
    total_pagado NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (total_pagado >= 0),
    CONSTRAINT uq_nomina_periodo UNIQUE (id_empleado, fecha_inicio, fecha_fin),
    CONSTRAINT chk_nomina_fechas CHECK (fecha_fin >= fecha_inicio)
);

CREATE TABLE cliente (
    id_cliente SERIAL PRIMARY KEY,
    tipo_documento VARCHAR(20) NOT NULL,
    numero_documento VARCHAR(50) NOT NULL,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    telefono VARCHAR(30),
    fecha_nacimiento DATE NOT NULL,
    CONSTRAINT uq_cliente_doc UNIQUE (tipo_documento, numero_documento)
);

-- ============================================================================
-- 2. PRODUCTOS, INGREDIENTES Y PROVEEDORES
-- ============================================================================

CREATE TABLE producto (
    id_producto SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    precio_venta NUMERIC(12,2) NOT NULL CHECK (precio_venta >= 0),
    cantidad_disponible NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (cantidad_disponible >= 0),
    estado VARCHAR(20) DEFAULT 'activo' CHECK (estado IN ('activo', 'inactivo', 'agotado'))
);

CREATE TABLE ingrediente (
    id_ingrediente SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    unidad_medida VARCHAR(20) NOT NULL,
    cantidad_disponible NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (cantidad_disponible >= 0),
    stock_minimo NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (stock_minimo >= 0)
);

CREATE TABLE producto_ingrediente (
    id_producto INT NOT NULL REFERENCES producto(id_producto) ON DELETE CASCADE,
    id_ingrediente INT NOT NULL REFERENCES ingrediente(id_ingrediente) ON DELETE CASCADE,
    cantidad_requerida NUMERIC(10,2) NOT NULL CHECK (cantidad_requerida > 0),
    PRIMARY KEY (id_producto, id_ingrediente)
);

CREATE TABLE proveedor (
    id_proveedor SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    documento VARCHAR(50) UNIQUE,
    telefono VARCHAR(30),
    direccion TEXT
);

CREATE TABLE proveedor_producto (
    id_proveedor INT NOT NULL REFERENCES proveedor(id_proveedor) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES producto(id_producto) ON DELETE CASCADE,
    precio_compra NUMERIC(12,2) NOT NULL CHECK (precio_compra >= 0),
    codigo_producto_proveedor VARCHAR(50),
    PRIMARY KEY (id_proveedor, id_producto)
);

CREATE TABLE proveedor_ingrediente (
    id_proveedor INT NOT NULL REFERENCES proveedor(id_proveedor) ON DELETE CASCADE,
    id_ingrediente INT NOT NULL REFERENCES ingrediente(id_ingrediente) ON DELETE CASCADE,
    precio_compra NUMERIC(12,2) NOT NULL CHECK (precio_compra >= 0),
    codigo_ingrediente_proveedor VARCHAR(50),
    PRIMARY KEY (id_proveedor, id_ingrediente)
);

-- ============================================================================
-- 3. VENTAS, COMPRAS E INVENTARIO
-- ============================================================================

CREATE TABLE venta (
    id_venta SERIAL PRIMARY KEY,
    id_cliente INT REFERENCES cliente(id_cliente) ON DELETE SET NULL,
    id_empleado INT NOT NULL REFERENCES empleado(id_empleado),
    fecha_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    metodo_pago VARCHAR(30) NOT NULL DEFAULT 'efectivo'
        CHECK (metodo_pago IN ('efectivo', 'tarjeta', 'nequi', 'daviplata', 'transferencia')),
    subtotal NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (subtotal >= 0),
    descuento_total NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (descuento_total >= 0),
    total NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (total >= 0)
);

CREATE TABLE detalle_venta (
    id_detalle_venta SERIAL PRIMARY KEY,
    id_venta INT NOT NULL REFERENCES venta(id_venta) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES producto(id_producto),
    cantidad NUMERIC(10,2) NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(12,2) NOT NULL CHECK (precio_unitario >= 0),
    observaciones_preparacion TEXT
);

CREATE TABLE compra (
    id_compra SERIAL PRIMARY KEY,
    id_proveedor INT REFERENCES proveedor(id_proveedor) ON DELETE SET NULL,
    id_empleado INT NOT NULL REFERENCES empleado(id_empleado),
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tipo VARCHAR(30) NOT NULL CHECK (tipo IN ('compra_inventario', 'gasto_general')),
    concepto TEXT,
    total NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (total >= 0)
);

CREATE TABLE detalle_compra (
    id_detalle_compra SERIAL PRIMARY KEY,
    id_compra INT NOT NULL REFERENCES compra(id_compra) ON DELETE CASCADE,
    id_producto INT REFERENCES producto(id_producto),
    id_ingrediente INT REFERENCES ingrediente(id_ingrediente),
    cantidad NUMERIC(10,2) NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(12,2) NOT NULL CHECK (precio_unitario >= 0),
    CONSTRAINT chk_detalle_compra_articulo CHECK (
        (id_producto IS NOT NULL AND id_ingrediente IS NULL) OR
        (id_producto IS NULL AND id_ingrediente IS NOT NULL)
    )
);

CREATE TABLE movimiento_inventario (
    id_movimiento SERIAL PRIMARY KEY,
    id_empleado INT NOT NULL REFERENCES empleado(id_empleado),
    id_producto INT REFERENCES producto(id_producto),
    id_ingrediente INT REFERENCES ingrediente(id_ingrediente),
    fecha_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tipo_movimiento VARCHAR(30) NOT NULL CHECK (tipo_movimiento IN ('entrada', 'salida', 'ajuste', 'merma')),
    cantidad NUMERIC(10,2) NOT NULL CHECK (cantidad > 0),
    motivo TEXT,
    CONSTRAINT chk_movimiento_articulo CHECK (
        (id_producto IS NOT NULL AND id_ingrediente IS NULL) OR
        (id_producto IS NULL AND id_ingrediente IS NOT NULL)
    )
);

-- ============================================================================
-- 4. EVENTOS, ARTISTAS Y PROMOCIONES
-- ============================================================================

CREATE TABLE evento (
    id_evento SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    fecha DATE NOT NULL,
    hora_inicio TIME NOT NULL,
    hora_fin TIME,
    CONSTRAINT chk_evento_horario CHECK (hora_fin IS NULL OR hora_fin > hora_inicio)
);

CREATE TABLE artista (
    id_artista SERIAL PRIMARY KEY,
    nombre_artistico VARCHAR(100) NOT NULL,
    tipo_artista VARCHAR(50),
    contacto TEXT
);

CREATE TABLE evento_artista (
    id_evento INT NOT NULL REFERENCES evento(id_evento) ON DELETE CASCADE,
    id_artista INT NOT NULL REFERENCES artista(id_artista) ON DELETE CASCADE,
    tipo_presentacion VARCHAR(50),
    pago_acordado NUMERIC(12,2) CHECK (pago_acordado >= 0),
    PRIMARY KEY (id_evento, id_artista)
);

CREATE TABLE promocion (
    id_promocion SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    tipo_beneficio VARCHAR(50) NOT NULL,
    valor_beneficio NUMERIC(12,2) NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    condiciones TEXT,
    CONSTRAINT chk_promocion_fechas CHECK (fecha_fin >= fecha_inicio)
);

CREATE TABLE producto_promocion (
    id_producto INT NOT NULL REFERENCES producto(id_producto) ON DELETE CASCADE,
    id_promocion INT NOT NULL REFERENCES promocion(id_promocion) ON DELETE CASCADE,
    PRIMARY KEY (id_producto, id_promocion)
);

CREATE TABLE venta_promocion (
    id_venta INT NOT NULL REFERENCES venta(id_venta) ON DELETE CASCADE,
    id_promocion INT NOT NULL REFERENCES promocion(id_promocion) ON DELETE CASCADE,
    descuento_aportado NUMERIC(12,2) NOT NULL CHECK (descuento_aportado >= 0),
    PRIMARY KEY (id_venta, id_promocion)
);

CREATE TABLE evento_promocion (
    id_evento INT NOT NULL REFERENCES evento(id_evento) ON DELETE CASCADE,
    id_promocion INT NOT NULL REFERENCES promocion(id_promocion) ON DELETE CASCADE,
    hora_inicio TIME,
    hora_fin TIME,
    PRIMARY KEY (id_evento, id_promocion)
);

-- ============================================================================
-- 5. NÚCLEO RAG (VINCULADO AL DOMINIO)
-- ============================================================================

CREATE TABLE usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    rol VARCHAR(50) NOT NULL CHECK (rol IN (
        'administrador', 'cajero', 'mesero', 'barman', 'cliente_registrado', 'auditor'
    )),
    id_empleado INT UNIQUE REFERENCES empleado(id_empleado) ON DELETE SET NULL,
    id_cliente INT UNIQUE REFERENCES cliente(id_cliente) ON DELETE SET NULL,
    CONSTRAINT chk_usuario_vinculo CHECK (
        NOT (id_empleado IS NOT NULL AND id_cliente IS NOT NULL)
    )
);

CREATE TABLE documentos (
    id_doc SERIAL PRIMARY KEY,
    titulo VARCHAR(200) NOT NULL,
    tipo_documento VARCHAR(50),
    fecha DATE DEFAULT CURRENT_DATE,
    fuente VARCHAR(255),
    contenido_texto TEXT NOT NULL
);

CREATE TABLE documento_producto (
    id_doc INT NOT NULL REFERENCES documentos(id_doc) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES producto(id_producto) ON DELETE CASCADE,
    PRIMARY KEY (id_doc, id_producto)
);

CREATE TABLE documento_evento (
    id_doc INT NOT NULL REFERENCES documentos(id_doc) ON DELETE CASCADE,
    id_evento INT NOT NULL REFERENCES evento(id_evento) ON DELETE CASCADE,
    PRIMARY KEY (id_doc, id_evento)
);

CREATE TABLE documento_promocion (
    id_doc INT NOT NULL REFERENCES documentos(id_doc) ON DELETE CASCADE,
    id_promocion INT NOT NULL REFERENCES promocion(id_promocion) ON DELETE CASCADE,
    PRIMARY KEY (id_doc, id_promocion)
);

CREATE TABLE imagenes (
    id_img SERIAL PRIMARY KEY,
    id_doc INT REFERENCES documentos(id_doc) ON DELETE SET NULL,
    ruta_archivo VARCHAR(255) NOT NULL,
    descripcion TEXT
);

CREATE TABLE imagen_producto (
    id_img INT NOT NULL REFERENCES imagenes(id_img) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES producto(id_producto) ON DELETE CASCADE,
    PRIMARY KEY (id_img, id_producto)
);

CREATE TABLE imagen_evento (
    id_img INT NOT NULL REFERENCES imagenes(id_img) ON DELETE CASCADE,
    id_evento INT NOT NULL REFERENCES evento(id_evento) ON DELETE CASCADE,
    PRIMARY KEY (id_img, id_evento)
);

CREATE TABLE imagen_promocion (
    id_img INT NOT NULL REFERENCES imagenes(id_img) ON DELETE CASCADE,
    id_promocion INT NOT NULL REFERENCES promocion(id_promocion) ON DELETE CASCADE,
    PRIMARY KEY (id_img, id_promocion)
);

CREATE TABLE preguntas (
    id_pregunta SERIAL PRIMARY KEY,
    texto_pregunta TEXT NOT NULL,
    ground_truth TEXT NOT NULL,
    categoria VARCHAR(50) NOT NULL CHECK (
        categoria IN ('producto', 'ingrediente', 'evento', 'promocion', 'operacion', 'mixta')
    ),
    activa BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE consultas (
    id_consulta SERIAL PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
    id_pregunta INT REFERENCES preguntas(id_pregunta) ON DELETE SET NULL,
    texto_pregunta TEXT NOT NULL,
    estrategia_chunking VARCHAR(20) NOT NULL CHECK (
        estrategia_chunking IN ('fixed-size', 'sentence-aware', 'semantic')
    ),
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE embeddings_texto (
    id_embedding SERIAL PRIMARY KEY,
    id_doc INT NOT NULL REFERENCES documentos(id_doc) ON DELETE CASCADE,
    chunk_id INT NOT NULL,
    estrategia_chunking VARCHAR(20) NOT NULL CHECK (
        estrategia_chunking IN ('fixed-size', 'sentence-aware', 'semantic')
    ),
    chunk_texto TEXT NOT NULL,
    vector_embedding VECTOR(384) NOT NULL,
    modelo VARCHAR(100) NOT NULL DEFAULT 'paraphrase-multilingual-MiniLM-L12-v2',
    UNIQUE (id_doc, estrategia_chunking, chunk_id)
);

CREATE TABLE embeddings_imagen (
    id_embedding SERIAL PRIMARY KEY,
    id_img INT NOT NULL REFERENCES imagenes(id_img) ON DELETE CASCADE,
    vector_embedding VECTOR(512) NOT NULL,
    modelo VARCHAR(100) NOT NULL DEFAULT 'CLIP-ViT-B/32'
);

CREATE TABLE query_embeddings (
    id_qemb SERIAL PRIMARY KEY,
    id_consulta INT NOT NULL REFERENCES consultas(id_consulta) ON DELETE CASCADE,
    espacio VARCHAR(20) NOT NULL CHECK (espacio IN ('texto', 'clip')),
    modelo VARCHAR(100) NOT NULL,
    vector_texto VECTOR(384),
    vector_clip VECTOR(512),
    CONSTRAINT chk_query_embedding_espacio CHECK (
        (espacio = 'texto' AND vector_texto IS NOT NULL AND vector_clip IS NULL) OR
        (espacio = 'clip' AND vector_clip IS NOT NULL AND vector_texto IS NULL)
    )
);

CREATE TABLE resultados (
    id_resultado SERIAL PRIMARY KEY,
    id_consulta INT NOT NULL REFERENCES consultas(id_consulta) ON DELETE CASCADE,
    id_embedding INT REFERENCES embeddings_texto(id_embedding) ON DELETE CASCADE,
    id_img INT REFERENCES imagenes(id_img) ON DELETE CASCADE,
    posicion INT NOT NULL CHECK (posicion >= 1),
    score_similitud NUMERIC(5,4) NOT NULL CHECK (score_similitud BETWEEN -1.0000 AND 1.0000),
    CONSTRAINT chk_resultado_fuente CHECK (
        (id_embedding IS NOT NULL AND id_img IS NULL) OR
        (id_embedding IS NULL AND id_img IS NOT NULL)
    ),
    CONSTRAINT uq_resultado_posicion UNIQUE (id_consulta, posicion)
);

CREATE TABLE evaluaciones (
    id_eval SERIAL PRIMARY KEY,
    id_consulta INT UNIQUE NOT NULL REFERENCES consultas(id_consulta) ON DELETE CASCADE,
    faithfulness NUMERIC(4,3) CHECK (faithfulness BETWEEN 0.000 AND 1.000),
    answer_relevancy NUMERIC(4,3) CHECK (answer_relevancy BETWEEN 0.000 AND 1.000),
    context_recall NUMERIC(4,3) CHECK (context_recall BETWEEN 0.000 AND 1.000),
    modelo_eval VARCHAR(100),
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 6. ÍNDICES FK (consultas analíticas de ventas, inventario y RAG)
-- ============================================================================

CREATE INDEX idx_asistencia_empleado ON asistencia(id_empleado);
CREATE INDEX idx_nomina_empleado ON nomina(id_empleado);
CREATE INDEX idx_venta_cliente ON venta(id_cliente);
CREATE INDEX idx_venta_empleado ON venta(id_empleado);
CREATE INDEX idx_detalle_venta_venta ON detalle_venta(id_venta);
CREATE INDEX idx_detalle_venta_producto ON detalle_venta(id_producto);
CREATE INDEX idx_compra_proveedor ON compra(id_proveedor);
CREATE INDEX idx_compra_empleado ON compra(id_empleado);
CREATE INDEX idx_detalle_compra_compra ON detalle_compra(id_compra);
CREATE INDEX idx_detalle_compra_producto ON detalle_compra(id_producto);
CREATE INDEX idx_detalle_compra_ingrediente ON detalle_compra(id_ingrediente);
CREATE INDEX idx_movimiento_empleado ON movimiento_inventario(id_empleado);
CREATE INDEX idx_movimiento_producto ON movimiento_inventario(id_producto);
CREATE INDEX idx_movimiento_ingrediente ON movimiento_inventario(id_ingrediente);
CREATE INDEX idx_evento_artista_artista ON evento_artista(id_artista);
CREATE INDEX idx_producto_promocion_promocion ON producto_promocion(id_promocion);
CREATE INDEX idx_venta_promocion_promocion ON venta_promocion(id_promocion);
CREATE INDEX idx_evento_promocion_promocion ON evento_promocion(id_promocion);
CREATE INDEX idx_usuarios_empleado ON usuarios(id_empleado);
CREATE INDEX idx_usuarios_cliente ON usuarios(id_cliente);
CREATE INDEX idx_documento_producto_producto ON documento_producto(id_producto);
CREATE INDEX idx_documento_evento_evento ON documento_evento(id_evento);
CREATE INDEX idx_documento_promocion_promocion ON documento_promocion(id_promocion);
CREATE INDEX idx_imagenes_doc ON imagenes(id_doc);
CREATE INDEX idx_imagen_producto_producto ON imagen_producto(id_producto);
CREATE INDEX idx_imagen_evento_evento ON imagen_evento(id_evento);
CREATE INDEX idx_imagen_promocion_promocion ON imagen_promocion(id_promocion);
CREATE INDEX idx_consultas_usuario ON consultas(id_usuario);
CREATE INDEX idx_consultas_pregunta ON consultas(id_pregunta);
CREATE INDEX idx_consultas_estrategia ON consultas(estrategia_chunking);
CREATE INDEX idx_embeddings_texto_doc ON embeddings_texto(id_doc);
CREATE INDEX idx_embeddings_imagen_img ON embeddings_imagen(id_img);
CREATE INDEX idx_query_embeddings_consulta ON query_embeddings(id_consulta);
CREATE INDEX idx_resultados_consulta ON resultados(id_consulta);
CREATE INDEX idx_resultados_embedding ON resultados(id_embedding);
CREATE INDEX idx_resultados_img ON resultados(id_img);

-- ============================================================================
-- 7. ÍNDICES HNSW PARA BÚSQUEDA VECTORIAL
-- ============================================================================

CREATE INDEX embeddings_texto_hnsw
    ON embeddings_texto USING hnsw (vector_embedding vector_cosine_ops);

CREATE INDEX embeddings_imagen_hnsw
    ON embeddings_imagen USING hnsw (vector_embedding vector_cosine_ops);

-- ============================================================================
-- 8. TRIGGERS: TOTALES DE VENTA/COMPRA Y STOCK
-- ============================================================================

CREATE OR REPLACE FUNCTION trg_recalcular_totales_venta()
RETURNS TRIGGER AS $$
DECLARE
    v_id_venta INT;
BEGIN
    v_id_venta := COALESCE(NEW.id_venta, OLD.id_venta);

    UPDATE venta v
    SET subtotal = COALESCE(d.suma, 0),
        total = COALESCE(d.suma, 0) - v.descuento_total
    FROM (
        SELECT COALESCE(SUM(cantidad * precio_unitario), 0) AS suma
        FROM detalle_venta
        WHERE id_venta = v_id_venta
    ) d
    WHERE v.id_venta = v_id_venta;

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_detalle_venta_totales
AFTER INSERT OR UPDATE OR DELETE ON detalle_venta
FOR EACH ROW
EXECUTE FUNCTION trg_recalcular_totales_venta();

CREATE OR REPLACE FUNCTION trg_recalcular_total_compra()
RETURNS TRIGGER AS $$
DECLARE
    v_id_compra INT;
BEGIN
    v_id_compra := COALESCE(NEW.id_compra, OLD.id_compra);

    UPDATE compra c
    SET total = COALESCE(d.suma, 0)
    FROM (
        SELECT COALESCE(SUM(cantidad * precio_unitario), 0) AS suma
        FROM detalle_compra
        WHERE id_compra = v_id_compra
    ) d
    WHERE c.id_compra = v_id_compra;

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_detalle_compra_total
AFTER INSERT OR UPDATE OR DELETE ON detalle_compra
FOR EACH ROW
EXECUTE FUNCTION trg_recalcular_total_compra();

CREATE OR REPLACE FUNCTION trg_aplicar_movimiento_stock()
RETURNS TRIGGER AS $$
DECLARE
    v_delta NUMERIC(10,2);
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.tipo_movimiento IN ('entrada', 'ajuste') THEN
            v_delta := NEW.cantidad;
        ELSE
            v_delta := -NEW.cantidad;
        END IF;

        IF NEW.id_producto IS NOT NULL THEN
            UPDATE producto
            SET cantidad_disponible = cantidad_disponible + v_delta
            WHERE id_producto = NEW.id_producto;
        ELSE
            UPDATE ingrediente
            SET cantidad_disponible = cantidad_disponible + v_delta
            WHERE id_ingrediente = NEW.id_ingrediente;
        END IF;
        RETURN NEW;
    END IF;

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_movimiento_stock
AFTER INSERT ON movimiento_inventario
FOR EACH ROW
EXECUTE FUNCTION trg_aplicar_movimiento_stock();

CREATE OR REPLACE FUNCTION trg_stock_por_detalle_venta()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE producto
        SET cantidad_disponible = cantidad_disponible - NEW.cantidad
        WHERE id_producto = NEW.id_producto;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE producto
        SET cantidad_disponible = cantidad_disponible + OLD.cantidad
        WHERE id_producto = OLD.id_producto;
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        UPDATE producto
        SET cantidad_disponible = cantidad_disponible + OLD.cantidad - NEW.cantidad
        WHERE id_producto = NEW.id_producto;
        RETURN NEW;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_detalle_venta_stock
AFTER INSERT OR UPDATE OR DELETE ON detalle_venta
FOR EACH ROW
EXECUTE FUNCTION trg_stock_por_detalle_venta();

CREATE OR REPLACE FUNCTION trg_stock_por_detalle_compra()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.id_producto IS NOT NULL THEN
            UPDATE producto
            SET cantidad_disponible = cantidad_disponible + NEW.cantidad
            WHERE id_producto = NEW.id_producto;
        ELSE
            UPDATE ingrediente
            SET cantidad_disponible = cantidad_disponible + NEW.cantidad
            WHERE id_ingrediente = NEW.id_ingrediente;
        END IF;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        IF OLD.id_producto IS NOT NULL THEN
            UPDATE producto
            SET cantidad_disponible = cantidad_disponible - OLD.cantidad
            WHERE id_producto = OLD.id_producto;
        ELSE
            UPDATE ingrediente
            SET cantidad_disponible = cantidad_disponible - OLD.cantidad
            WHERE id_ingrediente = OLD.id_ingrediente;
        END IF;
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_detalle_compra_stock
AFTER INSERT OR DELETE ON detalle_compra
FOR EACH ROW
EXECUTE FUNCTION trg_stock_por_detalle_compra();

-- Mayoría de edad (zona bar): se valida en aplicación con cliente.fecha_nacimiento
-- (edad >= 18) al autorizar acceso a la zona restringida.
