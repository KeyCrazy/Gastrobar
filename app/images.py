"""Imágenes sintéticas más discriminativas para CLIP (formas reconocibles, no solo círculos)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _font(size: int):
    for name in (
        "arial.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _label(draw, text, y=430):
    draw.rectangle((20, y - 10, 492, 500), fill=(15, 15, 15))
    font = _font(26)
    draw.text((36, y), text[:28], fill=(255, 255, 255), font=font)


def _scene_key(label: str) -> str:
    t = label.lower()
    if any(x in t for x in ("cerveza", "beer", "ipa")):
        return "cerveza"
    if any(x in t for x in ("aguardiente", "botella")):
        return "botella"
    if any(x in t for x in ("canelazo", "cóctel", "coctel", "mojito", "sour")):
        return "coctel"
    if any(x in t for x in ("café", "cafe", "grano")):
        return "cafe"
    if "trucha" in t or "pescado" in t:
        return "trucha"
    if any(x in t for x in ("bandeja", "ajiaco", "hamburguesa", "nachos", "empanada", "arepa", "brownie", "queso", "tabla")):
        return "comida"
    if any(x in t for x in ("jugo", "mora", "lulo", "frijol", "guascas", "hierbabuena")):
        return "ingrediente"
    if any(x in t for x in ("trova", "dj", "brunch", "martes", "sábado", "sabado", "noche", "evento")):
        return "evento"
    if any(x in t for x in ("promo", "lunes", "happy", "afiche")):
        return "promo"
    return "generic"


def _draw_cerveza(draw):
    draw.rectangle((0, 0, 512, 512), fill=(210, 170, 70))
    draw.rectangle((190, 120, 300, 400), fill=(245, 200, 60), outline=(80, 50, 10), width=4)
    draw.rectangle((190, 90, 300, 140), fill=(250, 250, 250))  # espuma
    draw.ellipse((160, 180, 220, 280), outline=(80, 50, 10), width=4)  # asa


def _draw_botella(draw):
    draw.rectangle((0, 0, 512, 512), fill=(40, 70, 40))
    draw.rectangle((230, 80, 280, 150), fill=(200, 220, 160))  # cuello
    draw.polygon([(180, 150), (330, 150), (310, 420), (200, 420)], fill=(220, 200, 60))
    draw.rectangle((210, 220, 300, 300), fill=(20, 80, 30))


def _draw_coctel(draw):
    draw.rectangle((0, 0, 512, 512), fill=(25, 40, 70))
    draw.polygon([(256, 120), (360, 280), (152, 280)], fill=(255, 140, 40))
    draw.rectangle((248, 280, 264, 400), fill=(220, 220, 220))
    draw.ellipse((200, 390, 312, 430), fill=(220, 220, 220))
    draw.ellipse((300, 150, 340, 190), fill=(255, 80, 80))  # guarnición


def _draw_cafe(draw):
    draw.rectangle((0, 0, 512, 512), fill=(120, 80, 40))
    draw.ellipse((150, 160, 360, 360), fill=(90, 50, 20), outline=(40, 20, 10), width=4)
    draw.ellipse((180, 190, 330, 330), fill=(60, 30, 10))
    draw.arc((340, 200, 420, 300), 270, 90, fill=(40, 20, 10), width=6)


def _draw_trucha(draw):
    draw.rectangle((0, 0, 512, 512), fill=(30, 90, 120))
    draw.ellipse((80, 180, 420, 320), fill=(180, 210, 230))
    draw.polygon([(420, 250), (480, 220), (480, 280)], fill=(180, 210, 230))
    draw.ellipse((140, 230, 170, 260), fill=(20, 20, 20))
    draw.polygon([(250, 180), (290, 140), (300, 190)], fill=(150, 190, 210))


def _draw_comida(draw):
    draw.rectangle((0, 0, 512, 512), fill=(160, 50, 40))
    draw.ellipse((90, 90, 420, 400), fill=(240, 230, 210))
    draw.ellipse((160, 160, 260, 250), fill=(140, 70, 30))  # frijol/carne
    draw.ellipse((250, 170, 350, 260), fill=(220, 180, 60))  # plátano
    draw.rectangle((180, 280, 330, 330), fill=(250, 240, 200))  # arepa
    draw.ellipse((300, 280, 360, 340), fill=(250, 200, 50))  # huevo


def _draw_ingrediente(draw):
    draw.rectangle((0, 0, 512, 512), fill=(40, 100, 50))
    draw.ellipse((120, 140, 280, 320), fill=(180, 220, 40))
    draw.ellipse((240, 160, 400, 340), fill=(70, 160, 50))
    draw.rectangle((230, 80, 270, 160), fill=(90, 60, 20))


def _draw_evento(draw):
    draw.rectangle((0, 0, 512, 512), fill=(20, 20, 40))
    draw.polygon([(256, 80), (300, 200), (420, 200), (320, 280), (360, 400), (256, 320), (152, 400), (192, 280), (92, 200), (212, 200)], fill=(255, 210, 40))
    draw.rectangle((80, 420, 430, 470), fill=(180, 40, 40))


def _draw_promo(draw):
    draw.rectangle((0, 0, 512, 512), fill=(180, 30, 30))
    draw.rectangle((60, 120, 450, 360), fill=(255, 230, 0))
    font = _font(72)
    draw.text((140, 180), "2x1", fill=(180, 20, 20), font=font)


def _draw_generic(draw, idx):
    colors = [(90, 40, 40), (40, 90, 50), (40, 50, 100), (100, 70, 20)]
    draw.rectangle((0, 0, 512, 512), fill=colors[idx % 4])
    draw.rectangle((100, 100, 412, 380), fill=(240, 240, 240))


DRAWERS = {
    "cerveza": _draw_cerveza,
    "botella": _draw_botella,
    "coctel": _draw_coctel,
    "cafe": _draw_cafe,
    "trucha": _draw_trucha,
    "comida": _draw_comida,
    "ingrediente": _draw_ingrediente,
    "evento": _draw_evento,
    "promo": _draw_promo,
}


def generate_image(path: Path, label: str, idx: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (512, 512), (30, 30, 30))
    draw = ImageDraw.Draw(img)
    key = _scene_key(label)
    drawer = DRAWERS.get(key)
    if drawer:
        drawer(draw)
    else:
        _draw_generic(draw, idx)
    _label(draw, label)
    img.save(path)
