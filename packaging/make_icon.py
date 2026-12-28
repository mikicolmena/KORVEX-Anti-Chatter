"""Genera el icono de la app: el logo KORVEX con una insignia ⌨️ abajo a la derecha,
para distinguir Anti-Chatter de las demás apps KORVEX en la barra de tareas.

Uso (requiere Pillow y la fuente Noto Color Emoji):
    python3 packaging/make_icon.py

Escribe korvex/assets/korvex-antichatter.png (256 px) y KorvexLogo.ico (16–256 px).
La fuente original (KorvexLogo.png) no se modifica.
"""

import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "KorvexLogo.png")
OUT_PNG = os.path.join(ROOT, "korvex", "assets", "korvex-antichatter.png")
OUT_ICO = os.path.join(ROOT, "KorvexLogo.ico")
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
EMOJI = "⌨️"          # ⌨️
ACCENT = (0, 170, 255, 255)     # mismo azul que la interfaz (#00aaff)
SIZE = 1024                     # se dibuja grande y se reduce para que quede nítido


def _emoji(px):
    font = ImageFont.truetype(EMOJI_FONT, 109)       # Noto Color Emoji solo existe a 109 px
    img = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((80, 80), EMOJI, font=font, embedded_color=True, anchor="mm")
    img = img.crop(img.getbbox())
    scale = px / max(img.size)                       # ampliar (thumbnail solo reduce)
    return img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)


def build():
    logo = Image.open(SRC).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    logo.thumbnail((int(SIZE * 0.92), int(SIZE * 0.92)), Image.LANCZOS)
    canvas.alpha_composite(logo, (0, (SIZE - logo.height) // 2 - int(SIZE * 0.06)))

    # Insignia: el emoji ⌨️ grande, sobre una placa azul redondeada con borde blanco
    # (se distingue tanto en paneles oscuros como claros y aún se ve a 24 px).
    em = _emoji(int(SIZE * 0.50))
    pad, ring = int(SIZE * 0.045), int(SIZE * 0.025)
    w, h = em.width + 2 * pad, em.height + 2 * pad
    x0, y0 = SIZE - w, SIZE - h
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((x0, y0, SIZE - 1, SIZE - 1), radius=int(h * 0.3), fill=(255, 255, 255, 255))
    draw.rounded_rectangle((x0 + ring, y0 + ring, SIZE - 1 - ring, SIZE - 1 - ring),
                           radius=int(h * 0.3) - ring, fill=ACCENT)
    canvas.alpha_composite(em, (x0 + pad, y0 + pad))

    canvas.resize((256, 256), Image.LANCZOS).save(OUT_PNG, optimize=True)
    canvas.save(OUT_ICO, sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    print("OK:", OUT_PNG, OUT_ICO)


if __name__ == "__main__":
    build()
