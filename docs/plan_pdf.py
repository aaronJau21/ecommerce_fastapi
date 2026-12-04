import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = sys.argv[1]
ACCENT = colors.HexColor("#05998b")  # verde FastAPI
DARK = colors.HexColor("#1f2933")
MUTED = colors.HexColor("#52606d")
SOFT = colors.HexColor("#eef7f6")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=24,
                    textColor=DARK, alignment=TA_LEFT, spaceAfter=6)
SUB = ParagraphStyle("SUB", parent=ss["Normal"], fontSize=12, textColor=MUTED, spaceAfter=18)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=15,
                    textColor=ACCENT, spaceBefore=14, spaceAfter=6)
H3 = ParagraphStyle("H3", parent=ss["Heading3"], fontName="Helvetica-Bold", fontSize=11.5,
                    textColor=DARK, spaceBefore=8, spaceAfter=3)
P = ParagraphStyle("P", parent=ss["Normal"], fontSize=10, leading=14.5, textColor=DARK, spaceAfter=5)
LI = ParagraphStyle("LI", parent=P, leftIndent=14, bulletIndent=3, spaceAfter=2)
SMALL = ParagraphStyle("SMALL", parent=P, fontSize=9, textColor=MUTED)
CODE = ParagraphStyle("CODE", parent=ss["Code"], fontName="Courier", fontSize=8.8, leading=11.5,
                      backColor=SOFT, borderPadding=7, leftIndent=4, rightIndent=4,
                      spaceBefore=4, spaceAfter=10, textColor=DARK)
CELL = ParagraphStyle("CELL", parent=P, fontSize=9, leading=12, spaceAfter=0)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)


def table(rows, widths):
    data = [[Paragraph(c, CELLB if i == 0 else CELL) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d6d4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def bullets(items):
    return [Paragraph(i, LI, bulletText="•") for i in items]


# (título, objetivo, aprendes, pasos, archivos, entregable)
FASES = [
    ("Fase 0 · Fundamentos",
     "Entender cómo arranca FastAPI y cómo recibe datos por la URL.",
     ["La app y las rutas (<b>@app.get</b>)", "Path params: <b>/greetings/{name}</b>",
      "Query params: <b>?age=25</b>, opcionales y con valor por defecto",
      "Validación automática por tipos (<b>int</b>, <b>str</b>, <b>bool</b>)",
      "La documentación automática en <b>/docs</b>"],
     ["Hola mundo en <b>GET /</b> y levantarlo con <b>fastapi dev</b>.",
      "Reto: <b>GET /greetings/{name}</b>.",
      "Agregar un query param opcional y ver el error 422 si mandas un tipo incorrecto.",
      "Explorar /docs y probar desde ahí."],
     "main.py", "Una app con 2 o 3 rutas que reciben datos por la URL."),
    ("Fase 1 · Schemas y CRUD en memoria",
     "Recibir y devolver JSON validado sin base de datos todavía.",
     ["Pydantic: <b>BaseModel</b> y <b>Field</b> (min_length, gt...)",
      "Body en POST y PUT", "<b>response_model</b>: controlar qué sale",
      "Códigos de estado: 200, 201, 204, 404, 422", "<b>HTTPException</b>"],
     ["Crear <b>ProductIn</b> (entrada) y <b>ProductOut</b> (salida, con id).",
      "CRUD de productos sobre una lista en memoria: listar, ver uno, crear, editar, borrar.",
      "Devolver 404 cuando el id no existe y 201 al crear.",
      "Archivo <b>.http</b> para probar todos los casos, incluidos los inválidos."],
     "main.py, http/products.http", "CRUD completo funcionando (se pierde al reiniciar)."),
    ("Fase 2 · Estructura por features",
     "Ordenar el proyecto antes de que crezca.",
     ["<b>APIRouter</b>: el equivalente del controller", "<b>prefix</b> y <b>tags</b>",
      "<b>app.include_router</b>", "Por qué por features y no por capas"],
     ["Crear la carpeta <b>products/</b>.",
      "Mover las rutas a <b>products/router.py</b> y los schemas a <b>products/schemas.py</b>.",
      "Dejar <b>main.py</b> solo con la creación de la app y el include_router."],
     "products/router.py, products/schemas.py", "El mismo CRUD, pero ordenado."),
    ("Fase 3 · Base de datos (Postgres en Neon)",
     "Guardar los productos de verdad.",
     ["Configuración con <b>pydantic-settings</b> y <b>.env</b> (secretos fuera del código)",
      "SQLAlchemy 2: engine, sesión, <b>DeclarativeBase</b>, <b>Mapped</b>",
      "Inyección de dependencias: <b>Depends(get_db)</b>",
      "Dinero con <b>Decimal</b> / <b>Numeric</b>, nunca float"],
     ["<b>config.py</b> que lee DATABASE_URL del .env (y .env en .gitignore).",
      "<b>database.py</b> con el engine, la sesión y get_db.",
      "<b>products/models.py</b>: nombre, <b>slug</b>, descripción, precio, <b>stock</b>, imagen (URL), activo.",
      "Cambiar la lista en memoria por consultas reales."],
     "config.py, database.py, products/models.py", "Catálogo persistente en Postgres."),
    ("Fase 4 · Capa de servicio",
     "Separar las reglas del negocio de lo HTTP.",
     ["Responsabilidad única: el router habla HTTP y el service decide",
      "Errores de dominio traducidos a HTTP (409, 400...)",
      "Manejadores de excepciones globales"],
     ["Crear <b>products/service.py</b> y mover ahí las consultas y las reglas.",
      "Reglas: slug único (409), precio mayor que 0 y stock que nunca baje de 0.",
      "El router solo llama al service."],
     "products/service.py", "Un router delgado y las reglas testeables por separado."),
    ("Fase 5 · Categorías y catálogo",
     "Darle al front todo lo que necesita para mostrar la tienda.",
     ["ForeignKey y <b>relationship</b>", "Schemas anidados (un producto con su categoría)",
      "Filtros, búsqueda, orden y paginación con query params"],
     ["Feature <b>categories/</b> con su CRUD.",
      "<b>GET /products?category=zapatillas&amp;q=nike&amp;min_price=50&amp;sort=price&amp;page=2</b>.",
      "Respuesta paginada: items, total, página.",
      "Detalle por slug: <b>GET /products/{slug}</b>."],
     "categories/*", "Un catálogo listo para la página de la tienda."),
    ("Fase 6 · Usuarios, autenticación y roles",
     "Separar lo que puede hacer un cliente de lo que puede hacer un admin.",
     ["Hash de contraseñas (nunca en texto plano)", "Tokens JWT",
      "<b>OAuth2PasswordBearer</b> y el botón Authorize de /docs",
      "Dependencias <b>get_current_user</b> y <b>require_admin</b>"],
     ["Feature <b>users/</b>: registro, login y <b>GET /me</b>.",
      "Campo <b>role</b> (admin o customer).",
      "Solo el admin crea, edita y borra productos y categorías. El catálogo es público."],
     "users/*, auth.py", "Una API con login y permisos por rol."),
    ("Fase 7 · Carrito",
     "Que cada cliente arme su compra.",
     ["Relaciones usuario, carrito e items", "Endpoints atados al usuario logueado (sin id en la URL)",
      "Validar stock al agregar"],
     ["Feature <b>cart/</b>: ver carrito, agregar producto, cambiar cantidad, quitar y vaciar.",
      "No permitir más cantidad que el stock disponible.",
      "Total calculado en el servidor, nunca enviado por el cliente."],
     "cart/*", "Un carrito persistente por usuario."),
    ("Fase 8 · Pedidos (checkout)",
     "Convertir el carrito en una compra sin vender lo que no hay.",
     ["<b>Transacciones</b>: todo o nada", "Bloqueo de fila (<b>SELECT ... FOR UPDATE</b>) contra la doble venta",
      "Copiar el precio al pedido (si el producto cambia de precio, el pedido no cambia)",
      "Estados: pendiente, pagado, enviado, cancelado"],
     ["Feature <b>orders/</b>: <b>POST /orders</b> crea el pedido desde el carrito.",
      "En una sola transacción: validar stock, descontarlo, crear el pedido y vaciar el carrito.",
      "Pago simulado: <b>POST /orders/{id}/pay</b> lo marca como pagado.",
      "Cliente: \"mis pedidos\". Admin: todos los pedidos y cambio de estado."],
     "orders/*", "Un checkout completo y seguro."),
    ("Fase 9 · Tests",
     "Saber que todo funciona sin probarlo a mano.",
     ["pytest", "<b>TestClient</b>",
      "<b>dependency_overrides</b>: cambiar la BD real por una de pruebas"],
     ["Configurar pytest con una BD de pruebas.",
      "Tests del catálogo y de los permisos (cliente intentando crear un producto: 403).",
      "Tests del checkout: sin stock falla y el stock queda intacto."],
     "tests/", "uv run pytest en verde."),
    ("Fase 10 · Migraciones con Alembic",
     "Cambiar las tablas sin perder datos.",
     ["Por qué <b>create_all</b> no basta (no modifica tablas existentes)",
      "Autogenerar y aplicar migraciones"],
     ["Inicializar Alembic y conectarlo a los modelos.",
      "Primera migración y luego una segunda (agregar una columna)."],
     "alembic/", "Un esquema versionado como el código."),
    ("Fase 11 · Preparar la API para el front",
     "Que Next.js pueda consumir la API sin sorpresas.",
     ["<b>CORS</b>: permitir el origen del front", "Formato de errores consistente",
      "Generar los tipos de TypeScript desde <b>/openapi.json</b>"],
     ["Configurar CORSMiddleware con el origen de Next.js desde el .env.",
      "Revisar que todos los errores tengan el mismo formato.",
      "Datos de prueba (seed): categorías, productos y un usuario admin."],
     "seed.py", "Una API lista para conectar."),
    ("Fase 12 · Front en Next.js",
     "La tienda que ve el cliente y el panel del admin.",
     ["App Router, Server Components y fetch a la API",
      "Sesión con el JWT (cookie httpOnly)", "Formularios y estados de carga"],
     ["Catálogo con filtros y paginación, y detalle de producto.",
      "Registro, login y carrito.",
      "Checkout y \"mis pedidos\".",
      "Panel admin: productos, categorías y pedidos."],
     "proyecto Next.js aparte", "El ecommerce completo, de punta a punta."),
]

story = [
    Paragraph("Plan de estudio: Ecommerce con FastAPI + Next.js", H1),
    Paragraph("Proyecto: <b>Ecommerce</b>. Primero la API en FastAPI (catálogo, usuarios, carrito y pedidos) "
              "y después el front en Next.js, paso a paso y con buenas prácticas.", SUB),
    Paragraph("La idea", H2),
    Paragraph("Vamos a construir una tienda online que crece por fases. Primero la API completa y después el front. Cada fase introduce un concepto "
              "nuevo de FastAPI y deja algo funcionando. Tú escribes el código y yo te guío y lo reviso. "
              "Los archivos se crean cuando aparece el problema que resuelven, no antes: así entiendes "
              "para qué sirve cada uno.", P),
    Paragraph("Stack", H3),
    table([["Pieza", "Herramienta", "Para qué"],
           ["Lenguaje", "Python 3.12 + uv", "Entorno y dependencias"],
           ["Framework", "FastAPI", "Rutas, validación y docs automáticas"],
           ["Validación", "Pydantic", "Schemas de entrada y salida"],
           ["Configuración", "pydantic-settings + .env", "Secretos fuera del código"],
           ["Base de datos", "PostgreSQL (Neon)", "Persistencia"],
           ["ORM", "SQLAlchemy 2 + psycopg 3", "Tablas como clases de Python"],
           ["Tests", "pytest + TestClient", "Verificación automática"],
           ["Migraciones", "Alembic", "Versionar el esquema"],
           ["Front", "Next.js (React)", "La tienda y el panel admin"]],
          [3.2 * cm, 5 * cm, 8.3 * cm]),
    Paragraph("Buenas prácticas que vamos a seguir", H2),
    *bullets([
        "<b>Organización por features</b>: una carpeta por tema (products/, users/), no por capas.",
        "<b>Router delgado</b>: el router solo habla HTTP y la lógica va en el service.",
        "<b>Schemas separados de los modelos</b>: lo que viaja por HTTP no es igual a la tabla.",
        "<b>Secretos en .env</b>, nunca en el código ni en git.",
        "<b>Códigos HTTP correctos</b>: 201 al crear, 204 al borrar, 404 si no existe.",
        "<b>Nada de estructura \"por si acaso\"</b>: cada archivo nace cuando hace falta.",
        "<b>Convenciones de la comunidad</b>: router.py, schemas.py, models.py y service.py.",
        "<b>El servidor manda en el dinero</b>: precios y totales se calculan en la API, nunca se confía en el front.",
        "<b>Dinero con Decimal</b>: float acumula errores de redondeo.",
    ]),
    Paragraph("Estructura final", H2),
    Preformatted(
        "src/estudio_fastapi/\n"
        "|-- main.py          # crea la app y conecta los routers\n"
        "|-- config.py        # lee variables de entorno (.env)\n"
        "|-- database.py      # engine, sesión y get_db\n"
        "|-- auth.py          # JWT y get_current_user\n"
        "|-- products/\n"
        "|   |-- router.py    # endpoints (el \"controller\")\n"
        "|   |-- schemas.py   # entrada y salida HTTP (los \"DTOs\")\n"
        "|   |-- models.py    # tablas SQLAlchemy (las \"entities\")\n"
        "|   `-- service.py   # lógica de negocio (los \"use cases\")\n"
        "|-- categories/      # misma forma que products/\n"
        "|-- users/           # registro, login y roles\n"
        "|-- cart/            # carrito del usuario\n"
        "`-- orders/          # checkout y estados del pedido\n"
        "tests/               # pytest\n"
        "alembic/             # migraciones\n"
        "http/                # archivos .http para probar a mano", CODE),
    Paragraph("Equivalencias con NestJS", H3),
    table([["NestJS", "FastAPI"],
           ["Controller", "APIRouter (router.py)"],
           ["DTO + class-validator", "Schema Pydantic (schemas.py)"],
           ["Entity (TypeORM)", "Modelo SQLAlchemy (models.py)"],
           ["Service / use case", "service.py"],
           ["Inyección por constructor", "Depends()"],
           ["Guard", "Dependencia get_current_user"],
           ["Module", "Carpeta de la feature + include_router"]],
          [8.25 * cm, 8.25 * cm]),
    PageBreak(),
    Paragraph("Las fases, paso a paso", H1),
    Paragraph("Marca cada casilla al terminar. Una fase está completa cuando su entregable funciona.", SUB),
]

# Progreso: (fase, paso) terminados. Actualizar aquí y regenerar.
HECHOS = {(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2), (3, 0), (3, 1), (3, 2), (3, 3), (4, 0), (4, 1), (4, 2)}
DONE = ParagraphStyle("DONE", parent=LI, textColor=MUTED, bulletColor=ACCENT, bulletFontName="Helvetica-Bold")
DONE_BULLET = "[X]"


def estado(n, pasos):
    hechos = sum((n, i) in HECHOS for i in range(len(pasos)))
    if hechos == len(pasos):
        return ' <font color="#05998b" size="10">COMPLETA</font>'
    if hechos:
        return f' <font color="#c2410c" size="10">EN CURSO ({hechos}/{len(pasos)})</font>'
    return ""


for n, (titulo, objetivo, aprendes, pasos, archivos, entregable) in enumerate(FASES):
    bloque = [
        Paragraph(titulo + estado(n, pasos), H2),
        Paragraph(f"<b>Objetivo:</b> {objetivo}", P),
        Paragraph("Qué aprendes", H3), *bullets(aprendes),
        Paragraph("Pasos", H3),
        *[Paragraph(p, DONE, bulletText=DONE_BULLET) if (n, i) in HECHOS
          else Paragraph(p, LI, bulletText="[  ]") for i, p in enumerate(pasos)],
        Spacer(1, 4),
        Paragraph(f"<b>Archivos nuevos:</b> {archivos} &nbsp;&nbsp;|&nbsp;&nbsp; "
                  f"<b>Entregable:</b> {entregable}", SMALL),
    ]
    story.append(KeepTogether(bloque))

story += [
    Paragraph("Comandos de referencia", H2),
    Preformatted(
        "uv run fastapi dev src/estudio_fastapi/main.py   # servidor con recarga\n"
        "uv add <paquete>                                 # agregar dependencia\n"
        "uv run pytest                                    # correr tests\n"
        "uv run alembic revision --autogenerate -m \"msg\"  # nueva migración\n"
        "uv run alembic upgrade head                      # aplicar migraciones", CODE),
    Paragraph("Opcional al final: pagos reales (Stripe o Mercado Pago), subida de imágenes (S3 o Cloudinary), Docker y despliegue.",
              SMALL),
]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.2 * cm, "Plan de estudio · Ecommerce con FastAPI + Next.js")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Página {doc.page}")
    canvas.restoreState()


SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm,
                  bottomMargin=2 * cm, title="Plan de estudio Ecommerce FastAPI + Next.js",
                  author="Aaron Jauregui").build(story, onFirstPage=footer, onLaterPages=footer)
print("ok", OUT)
