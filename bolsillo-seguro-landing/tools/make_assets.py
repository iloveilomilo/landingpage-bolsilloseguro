"""Genera los activos de imagen de la landing (iconos y OG image) con la paleta de la app.

Uso:  python tools/make_assets.py
Requiere Pillow (pip install pillow) y las fuentes Segoe UI de Windows.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "assets", "img")
os.makedirs(OUT, exist_ok=True)

PRIMARY = (78, 142, 162)
DEEP = (10, 65, 116)
NIGHT = (0, 29, 57)
TEAL = (42, 157, 143)
CREAM = (240, 245, 249)
GOLD = (212, 175, 55)

FONT_BOLD = r"C:/Windows/Fonts/segoeuib.ttf"
FONT_REG = r"C:/Windows/Fonts/segoeui.ttf"
FONT_SEMI = r"C:/Windows/Fonts/seguisb.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def diagonal_gradient(size, c1, c2):
    w, h = size
    base = Image.new("RGB", (w, h), c1)
    top = Image.new("RGB", (w, h), c2)
    mask = Image.new("L", (w, h))
    px = mask.load()
    for y in range(h):
        for x in range(0, w, 1):
            px[x, y] = int(255 * ((x / w) * 0.6 + (y / h) * 0.4))
    base.paste(top, (0, 0), mask)
    return base


def rounded_icon(size, radius_ratio=0.22, bg=PRIMARY, fg=(255, 255, 255)):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = diagonal_gradient((size, size), PRIMARY, DEEP)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=int(size * radius_ratio), fill=255
    )
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    s = size
    # billetera estilizada
    body = [s * 0.20, s * 0.31, s * 0.80, s * 0.71]
    d.rounded_rectangle(body, radius=int(s * 0.075), outline=fg, width=max(2, int(s * 0.045)))
    # bolsillo frontal
    pocket = [s * 0.605, s * 0.435, s * 0.845, s * 0.60]
    d.rounded_rectangle(pocket, radius=int(s * 0.045), fill=fg)
    # botón del bolsillo
    d.ellipse(
        [s * 0.700, s * 0.500, s * 0.748, s * 0.548],
        fill=PRIMARY,
    )
    return img


# --- favicon.svg (escalable, mismo dibujo que el icono) ---
favicon = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Bolsillo Seguro">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#4E8EA2"/>
      <stop offset="1" stop-color="#0A4174"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="14" fill="url(#g)"/>
  <rect x="13" y="20" width="38" height="26" rx="5" fill="none" stroke="#fff" stroke-width="3"/>
  <rect x="38" y="27" width="17" height="12" rx="3.5" fill="#fff"/>
  <circle cx="46" cy="33" r="2.2" fill="#4E8EA2"/>
</svg>
"""
with open(os.path.join(OUT, "favicon.svg"), "w", encoding="utf-8") as f:
    f.write(favicon)

# --- logo.svg (marca + nombre) ---
logo = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 64" role="img" aria-label="Bolsillo Seguro">
  <defs>
    <linearGradient id="g2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#4E8EA2"/>
      <stop offset="1" stop-color="#0A4174"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="16" fill="url(#g2)"/>
  <rect x="13" y="20" width="38" height="26" rx="5" fill="none" stroke="#fff" stroke-width="3"/>
  <rect x="38" y="27" width="17" height="12" rx="3.5" fill="#fff"/>
  <circle cx="46" cy="33" r="2.2" fill="#4E8EA2"/>
  <text x="78" y="31" font-family="Segoe UI, Arial, sans-serif" font-size="21" font-weight="700" fill="#0A4174">Bolsillo Seguro</text>
  <text x="78" y="49" font-family="Segoe UI, Arial, sans-serif" font-size="12.5" font-weight="600" fill="#5B7487">Finanzas en control</text>
</svg>
"""
with open(os.path.join(OUT, "logo.svg"), "w", encoding="utf-8") as f:
    f.write(logo)

# --- Iconos PNG ---
rounded_icon(512).save(os.path.join(OUT, "icon-512.png"))
rounded_icon(180).save(os.path.join(OUT, "apple-touch-icon.png"))
rounded_icon(32).save(os.path.join(OUT, "favicon-32.png"))

# --- OG image 1200x630 ---
W, H = 1200, 630
og = diagonal_gradient((W, H), DEEP, PRIMARY).convert("RGBA")
noise = Image.new("RGBA", (W, H), (0, 0, 0, 0))
nd = ImageDraw.Draw(noise)
nd.ellipse([W * 0.55, -H * 0.35, W * 1.25, H * 0.75], fill=(255, 255, 255, 26))
nd.ellipse([-W * 0.2, H * 0.5, W * 0.45, H * 1.3], fill=(42, 157, 143, 60))
og = Image.alpha_composite(og, noise)

d = ImageDraw.Draw(og)
# tarjeta blanca
card = [70, 78, W - 70, H - 78]
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle(
    [card[0], card[1] + 14, card[2], card[3] + 14], radius=40, fill=(0, 20, 40, 90)
)
og = Image.alpha_composite(og, shadow)
d = ImageDraw.Draw(og)
d.rounded_rectangle(card, radius=40, fill=(255, 255, 255, 255))

# icono de la app dentro de la tarjeta
icon = rounded_icon(108).convert("RGBA")
og.alpha_composite(icon, (126, 136))

d = ImageDraw.Draw(og)
f_title = font(FONT_BOLD, 60)
f_sub = font(FONT_REG, 29)
f_small = font(FONT_SEMI, 23)
f_chip = font(FONT_SEMI, 21)

d.text((260, 140), "Bolsillo Seguro", font=f_title, fill=NIGHT)
d.text((260, 214), "Finanzas en control", font=f_small, fill=(78, 142, 162))

headline = "Tus finanzas, en orden."
headline2 = "Tu bolsillo, seguro."
d.text((126, 282), headline, font=font(FONT_BOLD, 52), fill=DEEP)
d.text((126, 344), headline2, font=font(FONT_BOLD, 52), fill=TEAL)

desc = "Registra gastos con «180 uber ayer», escanea tickets con IA y controla"
desc2 = "presupuestos, metas de ahorro y deudas. PWA instalable y sin tiendas."
d.text((126, 416), desc, font=f_sub, fill=(70, 96, 112))
d.text((126, 452), desc2, font=f_sub, fill=(70, 96, 112))

chips = ["PWA instalable", "Escaneo con IA", "Web Push", "Modo oscuro"]
x = 126
y = 500
for text in chips:
    w = d.textlength(text, font=f_chip)
    d.rounded_rectangle([x, y, x + w + 34, y + 40], radius=20, fill=(240, 245, 249))
    d.text((x + 17, y + 8), text, font=f_chip, fill=(44, 94, 110))
    x += w + 44

og.convert("RGB").save(os.path.join(OUT, "og-image.png"), quality=92)
print("activos generados en", OUT)
