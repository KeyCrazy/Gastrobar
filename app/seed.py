from app.corpus import PREGUNTAS
from app.db import get_conn

PRODUCTOS = [
    ("Bandeja paisa", "Bandeja típica con frijol, chicharrón y hogao", 38000, 25, "activo"),
    ("Ajiaco", "Sopa de papa, pollo y guascas", 28000, 20, "activo"),
    ("Empanadas de pipián", "Tres empanadas de papa y maní", 14000, 40, "activo"),
    ("Arepa de chócolo", "Arepa de chócolo con queso campesino", 9000, 35, "activo"),
    ("Trucha al ajillo", "Filete de trucha con ajo y limón", 42000, 12, "activo"),
    ("Hamburguesa gastro", "Hamburguesa 180 g con salsa de café", 26000, 18, "activo"),
    ("Nachos", "Nachos con queso y guacamole", 22000, 22, "activo"),
    ("Aguardiente Amarillo", "Shot 60 ml de aguardiente", 8000, 80, "activo"),
    ("Cerveza artesanal", "IPA 330 ml", 12000, 60, "activo"),
    ("Canelazo sour", "Cóctel de aguardiente y lulo", 18000, 30, "activo"),
    ("Mojito de lulo", "Mojito con ron y lulo", 17000, 28, "activo"),
    ("Café caldense", "Café de filtro origen Caldas", 7000, 50, "activo"),
    ("Jugo de mora", "Jugo natural de mora", 8000, 40, "activo"),
    ("Brownie", "Brownie de chocolate y café", 11000, 15, "activo"),
    ("Tabla de quesos", "Tabla para dos personas", 32000, 10, "activo"),
]

INGREDIENTES = [
    ("Frijol cargamanto", "kg", 15, 8),
    ("Lulo", "kg", 9, 4),
    ("Guascas", "manojo", 20, 10),
    ("Trucha arcoíris", "kg", 10, 6),
    ("Aguardiente insumo", "ml", 9000, 3000),
    ("Café tostado", "kg", 8, 5),
    ("Hierbabuena", "manojo", 12, 8),
    ("Queso campesino", "kg", 6, 4),
    ("Maní", "kg", 3, 1),
    ("Pan brioche", "unidad", 24, 10),
]

EVENTOS = [
    ("Jueves de trova", "Trova y música andina", "2026-12-10", "20:00", "23:00"),
    ("Noche de canelazo", "DJ y canelazo sour", "2026-12-11", "21:00", "23:59"),
    ("Brunch cafetero", "Brunch dominical", "2026-12-13", "10:00", "14:00"),
    ("Martes ejecutivo", "Ajiaco ejecutivo", "2026-12-08", "12:00", "15:00"),
    ("Sabado trova urbana", "Trova urbana y tabla de quesos", "2026-12-12", "19:00", "22:00"),
]

PROMOS = [
    ("Lunes locos", "2x1 hamburguesa gastro", "2x1", 26000, "2026-01-01", "2026-12-31", "Lunes 18:00-21:00, no domicilio, no festivos"),
    ("2x1 canelazo", "2x1 canelazo sour en evento", "2x1", 18000, "2026-12-01", "2026-12-31", "Solo viernes 21:00-00:00, 18+"),
    ("Promo trova", "15% en trucha", "porcentaje", 15, "2026-12-01", "2026-12-31", "Solo durante Jueves de trova"),
    ("Almuerzo ejecutivo", "5000 menos en combo ajiaco+jugo", "valor", 5000, "2026-12-01", "2026-12-31", "Martes 12:00-15:00"),
    ("Happy hour", "Nachos 18000 y cerveza 9000", "precio_especial", 0, "2026-12-01", "2026-12-31", "Mar-vie 17:00-19:00"),
]


def seed():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM empleado")
    if cur.fetchone()[0] > 0:
        print("Seed ya aplicado, se omite.")
        conn.close()
        return

    cur.execute(
        """
        INSERT INTO empleado (tipo_documento, numero_documento, nombres, apellidos, telefono, cargo, salario_base)
        VALUES
        ('CC','1001','Laura','Gómez','3001111111','administrador',2800000),
        ('CC','1002','Carlos','Restrepo','3002222222','cajero',1600000),
        ('CC','1003','María','Castaño','3003333333','mesero',1400000),
        ('CC','1004','Andrés','Pérez','3004444444','barman',1500000)
        """
    )
    cur.execute(
        """
        INSERT INTO cliente (tipo_documento, numero_documento, nombres, apellidos, telefono, fecha_nacimiento)
        VALUES
        ('CC','2001','Sofía','López','3101111111','1996-04-12'),
        ('CC','2002','Diego','Ramírez','3102222222','2008-01-20'),
        ('CC','2003','Elena','Ruiz','3103333333','1990-11-02')
        """
    )
    for p in PRODUCTOS:
        cur.execute(
            """INSERT INTO producto (nombre, descripcion, precio_venta, cantidad_disponible, estado)
               VALUES (%s,%s,%s,%s,%s)""",
            p,
        )
    for ing in INGREDIENTES:
        cur.execute(
            """INSERT INTO ingrediente (nombre, unidad_medida, cantidad_disponible, stock_minimo)
               VALUES (%s,%s,%s,%s)""",
            ing,
        )
    cur.execute(
        """
        INSERT INTO proveedor (nombre, documento, telefono, direccion) VALUES
        ('Truchas del Páramo','9001','6-1111111','Villamaría'),
        ('Granos del Centro','9002','6-2222222','Manizales'),
        ('Cervezas del Ruiz','9003','6-3333333','Manizales'),
        ('Cooperativa Cafetera del Centro','9004','6-4444444','Chinchiná'),
        ('Lácteos Salamina','9005','6-5555555','Salamina'),
        ('Licores Caldas','9006','6-6666666','Manizales')
        """
    )
    recetas = [
        ("Bandeja paisa", "Frijol cargamanto", 0.08),
        ("Ajiaco", "Guascas", 0.2),
        ("Empanadas de pipián", "Maní", 0.04),
        ("Arepa de chócolo", "Queso campesino", 0.05),
        ("Trucha al ajillo", "Trucha arcoíris", 0.25),
        ("Hamburguesa gastro", "Pan brioche", 1),
        ("Canelazo sour", "Lulo", 0.08),
        ("Canelazo sour", "Aguardiente insumo", 45),
        ("Mojito de lulo", "Lulo", 0.07),
        ("Mojito de lulo", "Hierbabuena", 0.15),
        ("Café caldense", "Café tostado", 0.018),
        ("Brownie", "Café tostado", 0.01),
        ("Tabla de quesos", "Queso campesino", 0.2),
        ("Aguardiente Amarillo", "Aguardiente insumo", 60),
    ]
    for prod, ing, qty in recetas:
        cur.execute(
            """INSERT INTO producto_ingrediente (id_producto, id_ingrediente, cantidad_requerida)
               SELECT p.id_producto, i.id_ingrediente, %s FROM producto p, ingrediente i
               WHERE p.nombre=%s AND i.nombre=%s""",
            (qty, prod, ing),
        )
    cur.execute(
        """
        INSERT INTO proveedor_producto (id_proveedor, id_producto, precio_compra)
        SELECT pr.id_proveedor, p.id_producto, p.precio_venta * 0.45
        FROM proveedor pr, producto p
        WHERE (pr.nombre='Cervezas del Ruiz' AND p.nombre='Cerveza artesanal')
           OR (pr.nombre='Licores Caldas' AND p.nombre='Aguardiente Amarillo')
           OR (pr.nombre='Cooperativa Cafetera del Centro' AND p.nombre='Café caldense')
        """
    )
    cur.execute(
        """
        INSERT INTO proveedor_ingrediente (id_proveedor, id_ingrediente, precio_compra)
        SELECT pr.id_proveedor, i.id_ingrediente, 12000
        FROM proveedor pr, ingrediente i
        WHERE (pr.nombre='Truchas del Páramo' AND i.nombre='Trucha arcoíris')
           OR (pr.nombre='Granos del Centro' AND i.nombre='Frijol cargamanto')
           OR (pr.nombre='Lácteos Salamina' AND i.nombre='Queso campesino')
           OR (pr.nombre='Licores Caldas' AND i.nombre='Aguardiente insumo')
           OR (pr.nombre='Cooperativa Cafetera del Centro' AND i.nombre='Café tostado')
        """
    )
    for ev in EVENTOS:
        cur.execute(
            """INSERT INTO evento (nombre, descripcion, fecha, hora_inicio, hora_fin)
               VALUES (%s,%s,%s,%s,%s)""",
            ev,
        )
    cur.execute(
        """INSERT INTO artista (nombre_artistico, tipo_artista, contacto)
           VALUES ('Los Cuerdas del Cable','dúo','cuerdas@example.com'),
                  ('DJ Páramo','DJ','djparamo@example.com'),
                  ('Trova Urbana MK','trova','trova@example.com')"""
    )
    cur.execute(
        """
        INSERT INTO evento_artista (id_evento, id_artista, tipo_presentacion, pago_acordado)
        SELECT e.id_evento, a.id_artista, 'show', 250000
        FROM evento e, artista a
        WHERE (e.nombre='Jueves de trova' AND a.nombre_artistico='Los Cuerdas del Cable')
           OR (e.nombre='Noche de canelazo' AND a.nombre_artistico='DJ Páramo')
           OR (e.nombre='Brunch cafetero' AND a.nombre_artistico='Los Cuerdas del Cable')
           OR (e.nombre='Sabado trova urbana' AND a.nombre_artistico='Trova Urbana MK')
        """
    )
    for pr in PROMOS:
        cur.execute(
            """INSERT INTO promocion (nombre, descripcion, tipo_beneficio, valor_beneficio, fecha_inicio, fecha_fin, condiciones)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            pr,
        )
    links_pp = [
        ("Hamburguesa gastro", "Lunes locos"),
        ("Canelazo sour", "2x1 canelazo"),
        ("Trucha al ajillo", "Promo trova"),
        ("Ajiaco", "Almuerzo ejecutivo"),
        ("Jugo de mora", "Almuerzo ejecutivo"),
        ("Nachos", "Happy hour"),
        ("Cerveza artesanal", "Happy hour"),
    ]
    for prod, promo in links_pp:
        cur.execute(
            """INSERT INTO producto_promocion (id_producto, id_promocion)
               SELECT p.id_producto, pr.id_promocion FROM producto p, promocion pr
               WHERE p.nombre=%s AND pr.nombre=%s""",
            (prod, promo),
        )
    cur.execute(
        """
        INSERT INTO evento_promocion (id_evento, id_promocion, hora_inicio, hora_fin)
        SELECT e.id_evento, p.id_promocion, e.hora_inicio, e.hora_fin
        FROM evento e, promocion p
        WHERE (e.nombre='Jueves de trova' AND p.nombre='Promo trova')
           OR (e.nombre='Noche de canelazo' AND p.nombre='2x1 canelazo')
           OR (e.nombre='Martes ejecutivo' AND p.nombre='Almuerzo ejecutivo')
        """
    )
    cur.execute(
        """
        INSERT INTO usuarios (nombre, email, rol, id_empleado, id_cliente)
        SELECT 'Laura Gómez', 'laura@gastrobar.test', 'administrador', id_empleado, NULL::int FROM empleado WHERE numero_documento='1001'
        UNION ALL
        SELECT 'Carlos Restrepo', 'carlos@gastrobar.test', 'cajero', id_empleado, NULL::int FROM empleado WHERE numero_documento='1002'
        UNION ALL
        SELECT 'María Castaño', 'maria@gastrobar.test', 'mesero', id_empleado, NULL::int FROM empleado WHERE numero_documento='1003'
        UNION ALL
        SELECT 'Andrés Pérez', 'andres@gastrobar.test', 'barman', id_empleado, NULL::int FROM empleado WHERE numero_documento='1004'
        """
    )
    cur.execute(
        """
        INSERT INTO usuarios (nombre, email, rol, id_empleado, id_cliente)
        SELECT nombres || ' ' || apellidos, 'sofia@cliente.test', 'cliente_registrado', NULL::int, id_cliente
        FROM cliente WHERE numero_documento='2001'
        """
    )
    cur.execute(
        """
        INSERT INTO usuarios (nombre, email, rol) VALUES ('Auditor RAG', 'auditor@gastrobar.test', 'auditor')
        """
    )
    for q in PREGUNTAS:
        cur.execute(
            """INSERT INTO preguntas (texto_pregunta, ground_truth, categoria) VALUES (%s,%s,%s)""",
            (q["texto"], q["gt"], q["cat"]),
        )
    # venta de ejemplo
    cur.execute(
        """
        INSERT INTO venta (id_cliente, id_empleado, metodo_pago)
        SELECT c.id_cliente, e.id_empleado, 'nequi'
        FROM cliente c, empleado e
        WHERE c.numero_documento='2001' AND e.numero_documento='1003'
        RETURNING id_venta
        """
    )
    id_venta = cur.fetchone()[0]
    cur.execute(
        """
        INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unitario)
        SELECT %s, id_producto, 1, precio_venta FROM producto WHERE nombre='Bandeja paisa'
        """,
        (id_venta,),
    )
    conn.commit()
    conn.close()
    print("Seed de dominio OK.")


if __name__ == "__main__":
    seed()
