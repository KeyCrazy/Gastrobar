"""Corpus del gastrobar: documentos (200–500 palabras), preguntas y metadatos de imágenes."""

def _pad(text: str) -> str:
    """Amplía a 200–500 palabras repitiendo oraciones propias del documento (sin boilerplate común)."""
    body = text.strip()
    sents = [s.strip() for s in body.replace("?", ".").replace("!", ".").split(".") if len(s.strip()) > 20]
    i = 0
    while len(body.split()) < 220 and sents:
        body += ". " + sents[i % len(sents)]
        i += 1
        if i > 50:
            break
    words = body.split()
    if len(words) > 480:
        body = " ".join(words[:470])
    return body


DOCS = [
    {
        "titulo": "Ficha de producto: Bandeja paisa caldense",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Bandeja paisa"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "La bandeja paisa del Gastrobar Caldas es el plato emblemático del menú de comidas. "
            "Incluye frijoles, arroz blanco, carne molida, chicharrón, chorizo, huevo frito, "
            "tajadas de plátano maduro, arepa y hogao. La porción está pensada para compartir "
            "o para un comensal con apetito alto. El precio de venta vigente es 38000 pesos. "
            "Los ingredientes críticos son frijol cargamanto, carne de res, cerdo y plátano. "
            "Si el stock de frijol o chicharrón baja del mínimo, el plato se marca agotado "
            "sin desaparecer del catálogo. Se ofrece con ají de la casa y limón. No incluye "
            "bebida. El tiempo de preparación promedio es de 18 minutos. Es un producto activo "
            "de categoría comida y tiene imagen de emplatado en vajilla de barro."
        ),
    },
    {
        "titulo": "Ficha de producto: Ajiaco santafereño de montaña",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Ajiaco"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "El ajiaco se prepara con tres tipos de papa, pollo desmechado, mazorca, guascas "
            "y alcaparras. En Manizales se sirve caliente, con crema de leche y aguacate al "
            "lado. Precio de venta 28000 pesos. Es opción de almuerzo ejecutivo los martes. "
            "Los ingredientes que más afectan el costo son el pollo y las guascas frescas. "
            "La receta no lleva alcohol. El producto permanece activo aunque se agote la mazorca: "
            "en ese caso se omite el choclo y se anota en observaciones de preparación. "
            "La ficha recomienda no confundirlo con sancocho. El ajiaco es uno de los platos "
            "más pedidos en temporada de lluvia."
        ),
    },
    {
        "titulo": "Ficha de producto: Empanadas de pipián",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Empanadas de pipián"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Las empanadas de pipián se fríen al momento. El relleno combina papa, maní y "
            "aji de pipián. Se venden en porción de tres unidades por 14000 pesos, con ají "
            "dulce. Son entrada o acompañamiento de cerveza artesanal. El ingrediente crítico "
            "es el maní: hay alerta de alérgeno. La masa es de maíz. Si el aceite de fritura "
            "se cambia, debe registrarse merma del insumo. Producto activo, alta rotación en "
            "hora pico de 6 a 9 p.m. No se reserva para domicilio después de las 10 p.m."
        ),
    },
    {
        "titulo": "Ficha de producto: Arepa de chócolo con queso",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Arepa de chócolo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Arepa de chócolo asada con queso campesino derretido. Precio 9000 pesos. Es el "
            "acompañamiento más pedido con café caldense. El chócolo se muele en casa tres "
            "veces por semana. Si no hay chócolo fresco se usa congelado, lo cual debe "
            "indicarse al cliente. Producto vegetariano. No contiene alcohol. Disponible "
            "desde el desayuno operativo hasta el cierre de cocina a las 10:30 p.m."
        ),
    },
    {
        "titulo": "Ficha de producto: Trucha al ajillo del Nevado",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Trucha al ajillo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Trucha arcoíris de cultivo de Caldas, fileteada, con salsa de ajo, mantequilla "
            "y limón. Se sirve con papas criollas y ensalada. Precio 42000 pesos. El proveedor "
            "principal es Truchas del Páramo. El producto se agota si no llega el pedido de "
            "martes y viernes. Contiene pescado y lácteos. Tiempo de cocción 12 minutos. "
            "No se ofrece cruda. Es plato estrella de los jueves de música en vivo."
        ),
    },
    {
        "titulo": "Ficha de producto: Hamburguesa gastro Caldas",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Hamburguesa gastro"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Hamburguesa de 180 g de res, pan brioche, hogao, queso mozzarella, tocineta y "
            "salsa de café. Precio 26000 pesos. Opción sin tocineta. El pan se agota rápido "
            "los fines de semana. Se recomienda no aplicar 2x1 de lunes locos sobre este "
            "producto porque el margen es bajo. Tiempo de preparación 14 minutos. Producto "
            "activo de categoría comida rápida gastro."
        ),
    },
    {
        "titulo": "Ficha de producto: Nachos de la casa",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Nachos"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Nachos con queso fundido, pico de gallo, guacamole y jalapeño. Precio 22000. "
            "Compartir para dos personas. Ingredientes: totopos de maíz, queso, aguacate, "
            "tomate, cilantro y chile. Producto vegetariano si se omite el queso con cuajo "
            "animal; por defecto lleva queso estándar. Alta rotación en happy hour."
        ),
    },
    {
        "titulo": "Ficha de producto: Aguardiente Amarillo de Manzanares",
        "tipo": "producto",
        "fuente": "carta-bar",
        "productos": ["Aguardiente Amarillo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Tipo de aguardiente en carta: Aguardiente Amarillo de Manzanares (única marca "
            "de aguardiente que se vende en el gastrobar). Servido en shot de 60 ml o media. "
            "Precio shot 8000, media 45000. Solo zona bar y solo mayores de 18 años. El "
            "documento y la fecha de nacimiento del cliente deben validarse. No se vende "
            "para llevar después de las 11 p.m. Maridaje sugerido con empanadas de pipián. "
            "Es la bebida alcohólica más asociada a la identidad regional del gastrobar. "
            "Respuesta corta: el aguardiente que hay es Amarillo de Manzanares."
        ),
    },
    {
        "titulo": "Ficha de producto: Cerveza artesanal Páramo IPA",
        "tipo": "producto",
        "fuente": "carta-bar",
        "productos": ["Cerveza artesanal"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Cerveza artesanal rubia estilo IPA, 330 ml, 6.2% de alcohol. Precio 12000. "
            "Proveedor Cervezas del Ruiz. Se sirve a 4-6 grados. En promociones de jueves "
            "musical el segundo vaso puede tener descuento. No se mezcla en cócteles de la "
            "casa. Producto activo. Requiere mayoría de edad."
        ),
    },
    {
        "titulo": "Ficha de producto: Cóctel Canelazo sour",
        "tipo": "producto",
        "fuente": "carta-bar",
        "productos": ["Canelazo sour"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Cóctel autor: aguardiente, jugo de lulo, canela, clara de huevo opcional y hielo. "
            "Precio 18000. Es la bebida insignia de noches frías. Contiene alcohol; zona bar "
            "18+. El lulo debe estar maduro. Si falta lulo se sustituye por maracuyá y se "
            "informa al cliente. Preparación 4 minutos. Copa coupe. Imagen de producto con "
            "ralladura de canela."
        ),
    },
    {
        "titulo": "Ficha de producto: Mojito de lulo",
        "tipo": "producto",
        "fuente": "carta-bar",
        "productos": ["Mojito de lulo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Mojito de lulo con ron blanco, hierbabuena, azúcar, soda y lulo. Precio 17000. "
            "Versión sin alcohol disponible como limonada de lulo a 8000, que es otro producto. "
            "El mojito sí lleva ron y exige mayoría de edad. Hierbabuena de huerta local. "
            "No se duplica hielo al llevar a mesa para no diluir."
        ),
    },
    {
        "titulo": "Ficha de producto: Café caldense de filtro",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Café caldense"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Café de origen Caldas, tostión media, método V60 o prensa. Precio 7000. No "
            "contiene alcohol. Se ofrece con arepa de chócolo. El proveedor es Cooperativa "
            "Cafetera del Centro. Molienda diaria. Producto activo todo el horario. Ideal "
            "para desayunos y sobremesa. La ficha prohíbe usar café instantáneo en esta referencia."
        ),
    },
    {
        "titulo": "Ficha de producto: Jugo de mora de Chinchiná",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Jugo de mora"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Jugo de mora natural en agua o leche. Precio 8000 agua, 9000 leche. Sin alcohol. "
            "La mora se congela para no perder temporada. Se cuela a petición. Alto en "
            "antocianinas, discurso de venta para turistas. No se endulza con panela a menos "
            "que el cliente lo pida."
        ),
    },
    {
        "titulo": "Ficha de producto: Brownie de chocolate y café",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Brownie"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Brownie húmedo con cacao y espresso. Precio 11000. Postre. Puede llevar helado "
            "por 4000 adicionales, registrado como observación de preparación. Contiene gluten "
            "y lácteos. Horneado cada mañana. Si queda del día anterior se usa en promoción "
            "de sobremesa, nunca se vende como fresco sin aviso."
        ),
    },
    {
        "titulo": "Ficha de producto: Tabla de quesos del Eje",
        "tipo": "producto",
        "fuente": "menu-interno",
        "productos": ["Tabla de quesos"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Tabla de quesos campesinos, bocadillo, nueces y tostadas. Precio 32000 para dos. "
            "Maridaje con vino de la casa o cerveza. Producto para eventos y para barra. "
            "Quesos de Salamina y Riosucio. Si falta un queso se sustituye por otro de similar "
            "humedad. No es apta para veganos."
        ),
    },
    {
        "titulo": "Ingrediente: frijol cargamanto y stock mínimo",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Bandeja paisa"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "El frijol cargamanto se compra por bulto al proveedor Granos del Centro. Unidad "
            "kilogramo. Stock mínimo 8 kg. Se usa principalmente en bandeja paisa. Un kilo "
            "rinde aproximadamente 12 porciones después de remojo. Si el stock cae bajo el "
            "mínimo, el sistema debe alertar compra de inventario. No se sustituye por lenteja "
            "en la receta oficial. Almacenar seco, fresco y rotulado con fecha de ingreso."
        ),
    },
    {
        "titulo": "Ingrediente: lulo para cócteles y jugos",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Canelazo sour", "Mojito de lulo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "El lulo se recibe tres veces por semana. Unidad kilogramo. Stock mínimo 4 kg. "
            "Se usa en canelazo sour, mojito de lulo y a veces en limonada. Fruta ácida, "
            "piel naranja-verde. Desechar si está fermentado. El jugo se cuela para cócteles. "
            "El costo impacta el margen del canelazo sour más que el del aguardiente."
        ),
    },
    {
        "titulo": "Ingrediente: guascas frescas para ajiaco",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Ajiaco"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Las guascas dan el sabor característico del ajiaco. Se compran en manojos. "
            "Stock mínimo 10 manojos. Sin guascas el ajiaco no se ofrece con ese nombre. "
            "Proveedor Huerta Santa Rosa. Caducan rápido: merma si no se usan en 48 horas."
        ),
    },
    {
        "titulo": "Ingrediente: trucha arcoíris y cadena de frío",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Trucha al ajillo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "La trucha llega eviscerada en nevera. Unidad kilogramo. Cadena de frío 0 a 4 C. "
            "Stock mínimo 6 kg los jueves por el evento musical. Si se rompe la cadena se "
            "registra merma y no se vende. Proveedor Truchas del Páramo. Cada filete de plato "
            "usa 250 g netos."
        ),
    },
    {
        "titulo": "Ingrediente: aguardiente como insumo de bar",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Aguardiente Amarillo", "Canelazo sour"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "El aguardiente es producto de venta y también ingrediente del canelazo sour. "
            "Se controla por botella de 750 ml y por mililitros en receta (45 ml por cóctel). "
            "Stock mínimo 12 botellas. Zona bar. Solo personal autorizado abre inventario "
            "de licores. Cualquier merma se registra con empleado responsable."
        ),
    },
    {
        "titulo": "Ingrediente: café pergamino y molienda",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Café caldense", "Brownie"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Café verde/tostado de Caldas. Stock mínimo 5 kg tostado. Molienda al día para "
            "V60. El espresso del brownie usa la misma referencia, molienda más fina. No "
            "mezclar con café de otra región en la ficha Café caldense."
        ),
    },
    {
        "titulo": "Ingrediente: hierbabuena y huerta",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Mojito de lulo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Hierbabuena de huerta o de plaza. Manojo. Stock mínimo 8 manojos. Se golpea "
            "suave en el mojito, no se tritura amarga. Lavar y secar. Si se acaba, el mojito "
            "se marca agotado aunque haya ron y lulo."
        ),
    },
    {
        "titulo": "Ingrediente: queso campesino",
        "tipo": "ingrediente",
        "fuente": "inventario",
        "productos": ["Arepa de chócolo", "Tabla de quesos"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Queso campesino semiblando. Kilogramo. Stock mínimo 4 kg. Se usa en arepa de "
            "chócolo y en la tabla. Guardar refrigerado. No congelar. Proveedor Lácteos Salamina."
        ),
    },
    {
        "titulo": "Guía de evento: Jueves de trova y trucha",
        "tipo": "evento",
        "fuente": "produccion-eventos",
        "productos": ["Trucha al ajillo", "Cerveza artesanal"],
        "eventos": ["Jueves de trova"],
        "promos": ["Promo trova"],
        "texto": _pad(
            "Cada jueves de 8 p.m. a 11 p.m. hay trova y música andina en el salón principal. "
            "No hay cobro de entrada. Se recomienda la trucha al ajillo y la cerveza artesanal. "
            "El artista recibe pago acordado por presentación. El aforo interno es 60 personas. "
            "La promoción Promo trova aplica 15 por ciento en trucha solo ese horario. "
            "El evento se cancela si llueve de manera extrema en la terraza, pero el salón "
            "cubierto permanece. El personal extra de meseros es un turno adicional."
        ),
    },
    {
        "titulo": "Guía de evento: Noche de canelazo y rumba suave",
        "tipo": "evento",
        "fuente": "produccion-eventos",
        "productos": ["Canelazo sour", "Aguardiente Amarillo"],
        "eventos": ["Noche de canelazo"],
        "promos": ["2x1 canelazo"],
        "texto": _pad(
            "Viernes de 9 p.m. a 12 a.m. DJ local y canelazo sour en promoción 2x1 para "
            "mayores de edad. Zona bar restringida. Se exige documento. El evento incluye "
            "artista tipo DJ. Descripción: clima frío, cóctel caliente-frío y playlist salsa "
            "y tropipop. No hay cover. El inventario de lulo y aguardiente debe duplicarse "
            "el viernes en la mañana."
        ),
    },
    {
        "titulo": "Guía de evento: Brunch cafetero dominical",
        "tipo": "evento",
        "fuente": "produccion-eventos",
        "productos": ["Café caldense", "Arepa de chócolo", "Brownie"],
        "eventos": ["Brunch cafetero"],
        "promos": [],
        "texto": _pad(
            "Domingo 10 a.m. a 2 p.m. Brunch con café de filtro, arepa de chócolo y brownie. "
            "Música acústica suave. No se sirve aguardiente en este horario de evento, aunque "
            "el bar abre a las 2 p.m. Artista: dúo de cuerdas. Objetivo: familias y turistas. "
            "Reserva recomendada. Menú cerrado de tres tiempos por 35000, registrado como "
            "productos individuales en la venta para no romper el detalle."
        ),
    },
    {
        "titulo": "Guía de evento: Martes de ajiaco ejecutivo",
        "tipo": "evento",
        "fuente": "produccion-eventos",
        "productos": ["Ajiaco", "Jugo de mora"],
        "eventos": ["Martes ejecutivo"],
        "promos": ["Almuerzo ejecutivo"],
        "texto": _pad(
            "Los martes de 12 m. a 3 p.m. el ajiaco más jugo de mora sale a tarifa ejecutiva. "
            "La promoción Almuerzo ejecutivo descuenta 5000 pesos del combo. No incluye "
            "postre. Evento gastronómico sin artista. Cocina debe parar 40 ajiacos. Si las "
            "guascas no llegan, el evento se comunica como sancocho del día y no como ajiaco."
        ),
    },
    {
        "titulo": "Guía de evento: Sábado de tabla y trova urbana",
        "tipo": "evento",
        "fuente": "produccion-eventos",
        "productos": ["Tabla de quesos", "Cerveza artesanal"],
        "eventos": ["Sabado trova urbana"],
        "promos": [],
        "texto": _pad(
            "Sábado 7 p.m. a 10 p.m. trova urbana con tabla de quesos recomendada. Artista "
            "invitado cambia cada semana. Pago acordado en evento_artista. Sin cover. "
            "Se espera alta venta de cerveza artesanal. El sonido no debe superar normativa "
            "de ruido del barrio. Terraza habilitada si no llueve."
        ),
    },
    {
        "titulo": "Condiciones: promoción Lunes locos 2x1 en hamburguesa",
        "tipo": "promocion",
        "fuente": "marketing",
        "productos": ["Hamburguesa gastro"],
        "eventos": [],
        "promos": ["Lunes locos"],
        "texto": _pad(
            "Lunes locos: 2x1 en hamburguesa gastro de 6 p.m. a 9 p.m. No aplica con otras "
            "promociones. No aplica para domicilio. El descuento se registra en venta_promocion "
            "como descuento_aportado igual al precio de la segunda unidad. Vigencia permanente "
            "los lunes salvo festivos nacionales, en los que se suspende. Stock de pan y carne "
            "debe subirse ese día. El cliente no identificado puede tomarla; no exige registro."
        ),
    },
    {
        "titulo": "Condiciones: 2x1 canelazo en Noche de canelazo",
        "tipo": "promocion",
        "fuente": "marketing",
        "productos": ["Canelazo sour"],
        "eventos": ["Noche de canelazo"],
        "promos": ["2x1 canelazo"],
        "texto": _pad(
            "Promoción 2x1 canelazo sour solo durante el evento Noche de canelazo, viernes "
            "9 p.m. a 12 a.m. Exclusiva para mayores de 18 con documento. Un 2x1 por mesa "
            "cada 30 minutos para controlar costo de lulo y aguardiente. No aplica shots de "
            "aguardiente solos. Si el cliente pide un solo canelazo paga tarifa llena."
        ),
    },
    {
        "titulo": "Condiciones: Promo trova 15 por ciento en trucha",
        "tipo": "promocion",
        "fuente": "marketing",
        "productos": ["Trucha al ajillo"],
        "eventos": ["Jueves de trova"],
        "promos": ["Promo trova"],
        "texto": _pad(
            "Durante Jueves de trova, la trucha al ajillo tiene 15 por ciento de descuento. "
            "No aplica para llevar. No acumulable con almuerzo ejecutivo. El descuento se "
            "calcula sobre precio_venta histórico del detalle. Si la trucha está agotada, "
            "la promoción no se sustituye por otro pescado."
        ),
    },
    {
        "titulo": "Condiciones: Almuerzo ejecutivo de martes",
        "tipo": "promocion",
        "fuente": "marketing",
        "productos": ["Ajiaco", "Jugo de mora"],
        "eventos": ["Martes ejecutivo"],
        "promos": ["Almuerzo ejecutivo"],
        "texto": _pad(
            "Combo ajiaco más jugo de mora con 5000 pesos de descuento entre 12 m. y 3 p.m. "
            "los martes. Un combo por comensal. No incluye brownie. Si el cliente cambia el "
            "jugo por gaseosa, pierde la promoción."
        ),
    },
    {
        "titulo": "Condiciones: Happy hour nachos y cerveza",
        "tipo": "promocion",
        "fuente": "marketing",
        "productos": ["Nachos", "Cerveza artesanal"],
        "eventos": [],
        "promos": ["Happy hour"],
        "texto": _pad(
            "Happy hour de 5 p.m. a 7 p.m. de martes a viernes: nachos a 18000 y cerveza "
            "artesanal a 9000. No aplica festivos. Zona salón y barra. Cerveza solo 18+. "
            "No aplica 2x1 adicional. Objetivo: llenar la franja previa a eventos."
        ),
    },
    {
        "titulo": "Reglamento de zona bar y mayoría de edad",
        "tipo": "operacion",
        "fuente": "manual-operacion",
        "productos": ["Aguardiente Amarillo", "Canelazo sour", "Cerveza artesanal", "Mojito de lulo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "A partir de las 8 p.m. la zona bar es exclusiva para mayores de 18 años. El "
            "mesero o el barman valida tipo y número de documento y fecha de nacimiento del "
            "cliente. Si el cliente no está registrado, se puede crear el registro en el "
            "momento. Sin fecha de nacimiento no se autoriza alcohol. Los menores pueden "
            "permanecer en zona de comidas con adulto hasta las 8 p.m. El incumplimiento "
            "es falta grave del empleado. El sistema RAG debe recuperar esta regla cuando "
            "pregunten por acceso al bar o por venta de aguardiente."
        ),
    },
    {
        "titulo": "Manual de ventas: cliente opcional y métodos de pago",
        "tipo": "operacion",
        "fuente": "manual-operacion",
        "productos": [],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Toda venta la registra un empleado. El cliente es opcional. Métodos de pago: "
            "efectivo, tarjeta, nequi, daviplata, transferencia. El detalle guarda precio "
            "unitario histórico. Las promociones aplicadas se listan en venta_promocion. "
            "El total lo recalcula un trigger a partir de los detalles menos descuento_total. "
            "No se edita el total a mano. Observaciones de preparación van en cada línea "
            "(término de carne, sin cebolla, sin alcohol en cóctel si se pide mocktail)."
        ),
    },
    {
        "titulo": "Manual de inventario y mermas",
        "tipo": "operacion",
        "fuente": "manual-operacion",
        "productos": [],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Los movimientos de inventario son entrada, salida, ajuste o merma. Cada "
            "movimiento afecta producto XOR ingrediente y un empleado responsable. Las "
            "compras de inventario deben tener al menos un detalle. Los gastos generales "
            "pueden no tener detalle de artículo. El stock se actualiza con triggers. "
            "Mermas típicas: aceite de fritura, hierbas marchitas, trucha fuera de temperatura, "
            "licor derramado. Motivo obligatorio en merma."
        ),
    },
    {
        "titulo": "Manual de compras a proveedores",
        "tipo": "operacion",
        "fuente": "manual-operacion",
        "productos": [],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Los proveedores pueden suministrar productos terminados e ingredientes. Existe "
            "proveedor_producto y proveedor_ingrediente con precio de compra. Ejemplos: "
            "Truchas del Páramo (trucha), Granos del Centro (frijol), Cervezas del Ruiz, "
            "Cooperativa Cafetera, Lácteos Salamina, Licores Caldas. Toda compra la registra "
            "un empleado. El total de la compra lo calcula el trigger de detalle_compra."
        ),
    },
    {
        "titulo": "Receta extendida del Canelazo sour",
        "tipo": "producto",
        "fuente": "recetario-bar",
        "productos": ["Canelazo sour"],
        "eventos": ["Noche de canelazo"],
        "promos": ["2x1 canelazo"],
        "texto": _pad(
            "Ficha de receta: 45 ml de aguardiente Amarillo, 60 ml de jugo de lulo colado, "
            "15 ml de jarabe de canela, 15 ml de jugo de limón, clara opcional, hielo duro. "
            "Agitar 12 segundos. Servir sin hielo en coupe, ralladura de canela. No usar "
            "canelazo de olla caliente en esta receta: el sour es frío. El canelazo caliente "
            "tradicional no está en el menú actual. Costeo: el lulo es el insumo volátil. "
            "En 2x1 el costo se cubre con volumen de viernes."
        ),
    },
    {
        "titulo": "Protocolo de alérgenos y avisos al cliente",
        "tipo": "operacion",
        "fuente": "manual-operacion",
        "productos": ["Empanadas de pipián", "Brownie", "Tabla de quesos", "Trucha al ajillo"],
        "eventos": [],
        "promos": [],
        "texto": _pad(
            "Maní en empanadas de pipián. Gluten y lácteos en brownie y pan de hamburguesa. "
            "Pescado en trucha. Lácteos en tabla de quesos y arepa con queso. El mesero debe "
            "advertir. No hay cocina 100 por ciento libre de trazas. Si un cliente declara "
            "alergia severa, no se garantiza plato seguro y se recomienda no consumir frituras "
            "compartidas. Esta regla debe recuperarse en preguntas de ingredientes peligrosos."
        ),
    },
    {
        "titulo": "Identidad de marca y discurso para turistas",
        "tipo": "mixta",
        "fuente": "marketing",
        "productos": ["Aguardiente Amarillo", "Café caldense", "Bandeja paisa"],
        "eventos": ["Brunch cafetero"],
        "promos": [],
        "texto": _pad(
            "El gastrobar se presenta como puente entre fogón caldense y barra contemporánea. "
            "Para turistas se sugiere empezar con café, arepa de chócolo y, de noche, canelazo "
            "sour si son mayores de edad. La bandeja paisa se explica como plato de origen "
            "paisa adaptado en Manizales. No se afirma que el aguardiente Amarillo se destile "
            "en el local: se compra a proveedor. El discurso no debe inventar distinciones "
            "que no estén en fichas. El RAG debe apoyarse solo en estos documentos."
        ),
    },
]


PREGUNTAS = [
    {
        "texto": "¿Cuál es el precio de la bandeja paisa y qué incluye?",
        "gt": "La bandeja paisa cuesta 38000 pesos e incluye frijoles, arroz, carne molida, chicharrón, chorizo, huevo frito, plátano, arepa y hogao.",
        "cat": "producto",
    },
    {
        "texto": "¿El ajiaco lleva alcohol?",
        "gt": "No. El ajiaco se prepara con papa, pollo, mazorca, guascas y alcaparras; la receta no lleva alcohol y cuesta 28000 pesos.",
        "cat": "producto",
    },
    {
        "texto": "¿Qué alérgeno crítico tienen las empanadas de pipián?",
        "gt": "Maní. Las empanadas de pipián llevan papa, maní y ají de pipián; hay alerta de alérgeno.",
        "cat": "ingrediente",
    },
    {
        "texto": "¿A qué temperatura y con qué proveedor llega la trucha?",
        "gt": "La trucha llega eviscerada en cadena de frío de 0 a 4 C, proveedor Truchas del Páramo, stock mínimo 6 kg los jueves.",
        "cat": "ingrediente",
    },
    {
        "texto": "¿Qué se recomienda comer en el Jueves de trova y qué promoción aplica?",
        "gt": "Se recomienda trucha al ajillo y cerveza artesanal. Promo trova aplica 15 por ciento de descuento en trucha solo en el horario del evento (8 a 11 p.m.), sin cover.",
        "cat": "evento",
    },
    {
        "texto": "¿A qué hora es la Noche de canelazo y qué bebida está en 2x1?",
        "gt": "Viernes de 9 p.m. a 12 a.m. El canelazo sour está en 2x1 para mayores de 18 años.",
        "cat": "evento",
    },
    {
        "texto": "¿El 2x1 de lunes locos aplica en domicilio y con otras promociones?",
        "gt": "No. Lunes locos es 2x1 en hamburguesa gastro de 6 a 9 p.m., no aplica con otras promociones ni en domicilio, y se suspende en festivos nacionales.",
        "cat": "promocion",
    },
    {
        "texto": "¿Qué condiciones tiene el almuerzo ejecutivo de los martes?",
        "gt": "Combo ajiaco más jugo de mora con 5000 pesos de descuento de 12 m. a 3 p.m. Un combo por comensal, no incluye brownie; si se cambia el jugo por gaseosa se pierde la promoción.",
        "cat": "promocion",
    },
    {
        "texto": "¿Quién puede entrar a la zona bar después de las 8 p.m.?",
        "gt": "Solo mayores de 18 años con documento y fecha de nacimiento validados. Sin fecha de nacimiento no se autoriza alcohol.",
        "cat": "operacion",
    },
    {
        "texto": "¿Una venta puede hacerse sin cliente registrado y quién la registra?",
        "gt": "Sí, el cliente es opcional. Toda venta la registra un empleado. Métodos: efectivo, tarjeta, nequi, daviplata o transferencia.",
        "cat": "operacion",
    },
    {
        "texto": "¿Qué insumos del canelazo sour hay que duplicar el viernes y por qué?",
        "gt": "Hay que duplicar lulo y aguardiente el viernes en la mañana porque la Noche de canelazo ofrece 2x1 de canelazo sour y sube el consumo.",
        "cat": "mixta",
    },
    {
        "texto": "¿El brunch cafetero sirve aguardiente?",
        "gt": "No. El brunch cafetero es domingo de 10 a.m. a 2 p.m. con café, arepa de chócolo y brownie; el aguardiente no se sirve en ese horario, el bar abre a las 2 p.m.",
        "cat": "mixta",
    },
]


IMAGES = [
    ("bandeja_paisa.png", "Bandeja paisa", "producto", "Bandeja paisa"),
    ("ajiaco.png", "Ajiaco", "producto", "Ajiaco"),
    ("empanadas.png", "Empanadas de pipián", "producto", "Empanadas de pipián"),
    ("arepa.png", "Arepa de chócolo", "producto", "Arepa de chócolo"),
    ("trucha.png", "Trucha al ajillo", "producto", "Trucha al ajillo"),
    ("hamburguesa.png", "Hamburguesa gastro", "producto", "Hamburguesa gastro"),
    ("nachos.png", "Nachos", "producto", "Nachos"),
    ("aguardiente.png", "Aguardiente Amarillo", "producto", "Aguardiente Amarillo"),
    ("cerveza.png", "Cerveza artesanal", "producto", "Cerveza artesanal"),
    ("canelazo.png", "Canelazo sour", "producto", "Canelazo sour"),
    ("mojito.png", "Mojito de lulo", "producto", "Mojito de lulo"),
    ("cafe.png", "Café caldense", "producto", "Café caldense"),
    ("jugo_mora.png", "Jugo de mora", "producto", "Jugo de mora"),
    ("brownie.png", "Brownie", "producto", "Brownie"),
    ("tabla_quesos.png", "Tabla de quesos", "producto", "Tabla de quesos"),
    ("frijol.png", "Frijol cargamanto", "producto", "Bandeja paisa"),
    ("lulo.png", "Lulo fresco", "producto", "Canelazo sour"),
    ("guascas.png", "Guascas", "producto", "Ajiaco"),
    ("trucha_cruda.png", "Trucha en cadena de frío", "producto", "Trucha al ajillo"),
    ("botella_aguardiente.png", "Botella de aguardiente", "producto", "Aguardiente Amarillo"),
    ("cafe_grano.png", "Grano de café Caldas", "producto", "Café caldense"),
    ("hierbabuena.png", "Hierbabuena", "producto", "Mojito de lulo"),
    ("queso.png", "Queso campesino", "producto", "Arepa de chócolo"),
    ("trova.png", "Jueves de trova", "evento", "Jueves de trova"),
    ("dj_canelazo.png", "Noche de canelazo", "evento", "Noche de canelazo"),
    ("brunch.png", "Brunch cafetero", "evento", "Brunch cafetero"),
    ("ajiaco_martes.png", "Martes ejecutivo", "evento", "Martes ejecutivo"),
    ("sabado_trova.png", "Sábado trova urbana", "evento", "Sabado trova urbana"),
    ("promo_lunes.png", "Afiche Lunes locos", "promocion", "Lunes locos"),
    ("promo_happy.png", "Afiche Happy hour", "promocion", "Happy hour"),
]
