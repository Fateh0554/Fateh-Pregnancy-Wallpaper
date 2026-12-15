from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
SOURCE = ROOT / "pregnancy-wallpaper-fixed.png"
OUT = ROOT / "output" / "pregnancy.png"

LMP = date(2026, 7, 18)
EDD = date(2027, 4, 24)
TODAY = date.today()

if not SOURCE.exists():
    raise SystemExit("Missing pregnancy-wallpaper-fixed.png in repository root.")

im = Image.open(SOURCE).convert("RGB").resize((1536, 864), Image.Resampling.LANCZOS).convert("RGBA")
draw = ImageDraw.Draw(im)

font_path = ROOT / "fonts" / "NotoKufiArabic.ttf"
if not font_path.exists():
    raise SystemExit("Missing Noto Kufi Arabic font.")

def font(size):
    return ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)

elapsed = max(0, (TODAY - LMP).days)
weeks, rem = divmod(elapsed, 7)
remaining = max(0, (EDD - TODAY).days)

# A compact decorative card; the baby photograph remains visible around it.
x1, y1, x2, y2 = 405, 28, 1131, 462
card = Image.new("RGBA", im.size, (0, 0, 0, 0))
cd = ImageDraw.Draw(card)

# Soft ivory-pink translucent fill with layered ornamental borders.
cd.rounded_rectangle((x1, y1, x2, y2), radius=42,
                     fill=(255, 245, 249, 226),
                     outline=(190, 133, 105, 255), width=5)
cd.rounded_rectangle((x1 + 13, y1 + 13, x2 - 13, y2 - 13), radius=32,
                     outline=(222, 174, 151, 255), width=2)

# Small floral-style corner ornaments.
gold = (174, 119, 91, 255)
for cx, cy in [(x1 + 34, y1 + 34), (x2 - 34, y1 + 34),
               (x1 + 34, y2 - 34), (x2 - 34, y2 - 34)]:
    cd.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), outline=gold, width=3)
    cd.arc((cx - 22, cy - 22, cx + 22, cy + 22), 20, 160, fill=gold, width=3)
    cd.arc((cx - 22, cy - 22, cx + 22, cy + 22), 200, 340, fill=gold, width=3)

im = Image.alpha_composite(im, card)
draw = ImageDraw.Draw(im)

dark = (91, 42, 66, 255)
pink = (174, 79, 112, 255)

def center(text, y, size, color):
    draw.text((768, y), text, font=font(size), fill=color, anchor="mm",
              direction="rtl", language="ar")

center("رحلة الحمل", 88, 34, pink)
center(f"{weeks} أسبوع و {rem} أيام", 165, 47, dark)
center("عمر الحمل التقريبي", 228, 23, pink)
center(f"باقي {remaining} يوم", 307, 32, dark)
center("موعد الولادة: 24 أفريل 2027", 385, 26, dark)

OUT.parent.mkdir(parents=True, exist_ok=True)
im.convert("RGB").save(OUT, "PNG", optimize=True)
print(f"Generated {OUT} for {TODAY}: {weeks}w {rem}d, {remaining} days left.")
