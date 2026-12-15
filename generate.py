from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
SOURCE = ROOT / "file_00000000d7dc81f58c901c03f0ecbe59.png"
OUT = ROOT / "output" / "pregnancy.png"

LMP = date(2026, 7, 18)
EDD = date(2027, 4, 24)
TODAY = date.today()

if not SOURCE.exists():
    raise SystemExit(f"Missing source image: {SOURCE.name}")

# Preserve the uploaded image's full composition in the 16:9 wallpaper.
src = Image.open(SOURCE).convert("RGB")
target_w, target_h = 1536, 864
scale = max(target_w / src.width, target_h / src.height)
resized = src.resize((round(src.width * scale), round(src.height * scale)), Image.Resampling.LANCZOS)
left = (resized.width - target_w) // 2
top = (resized.height - target_h) // 2
im = resized.crop((left, top, left + target_w, top + target_h)).convert("RGBA")
draw = ImageDraw.Draw(im)

font_path = ROOT / "fonts" / "NotoKufiArabic.ttf"
if not font_path.exists():
    raise SystemExit("Missing Noto Kufi Arabic font.")

def font(size):
    return ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)

elapsed = max(0, (TODAY - LMP).days)
weeks, rem = divmod(elapsed, 7)
remaining = max(0, (EDD - TODAY).days)

# Text only: use the empty ornamental frame already present in the uploaded image.
# No new frame, card, background panel, or decorative border is drawn.
ink = (35, 73, 112, 255)
accent = (116, 82, 35, 255)
center_x = 918

def center(text, y, size, color):
    draw.text((center_x, y), text, font=font(size), fill=color, anchor="mm",
              direction="rtl", language="ar", stroke_width=0)

center("رحلة الحمل", 105, 34, accent)
center(f"{weeks} أسبوع و {rem} أيام", 174, 40, ink)
center("عمر الحمل التقريبي", 231, 23, accent)
center(f"باقي {remaining} يوم", 289, 31, ink)
center("موعد الولادة: 24 أفريل 2027", 345, 24, ink)

OUT.parent.mkdir(parents=True, exist_ok=True)
im.convert("RGB").save(OUT, "PNG", optimize=True)
print(f"Generated {OUT} for {TODAY}: {weeks}w {rem}d, {remaining} days left.")
