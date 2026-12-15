from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
import subprocess

ROOT = Path(__file__).parent
SOURCE = ROOT / "pregnancy-wallpaper-fixed.png"
OUT = ROOT / "output" / "pregnancy.png"

LMP = date(2026, 7, 18)
EDD = date(2027, 4, 24)
TODAY = date.today()

if not SOURCE.exists():
    raise SystemExit("Missing pregnancy-wallpaper-fixed.png in repository root.")

im = Image.open(SOURCE).convert("RGB").resize((1536, 864), Image.Resampling.LANCZOS)
# Cover the old baked-in lettering with one clean, opaque pastel panel at the top.
panel = Image.new("RGBA", im.size, (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
pd.rectangle((0, 0, 1536, 390),
             fill=(255, 242, 247, 255))
im = Image.alpha_composite(im.convert("RGBA"), panel)
draw = ImageDraw.Draw(im)

# Use the decorative Amiri Arabic calligraphy font.
def find_font(pattern):
    try:
        return subprocess.check_output(
            ["fc-match", "-f", "%{file}", pattern], text=True
        ).strip()
    except Exception:
        return ""

font_path = find_font("Amiri")
bold_path = find_font("Amiri:style=Bold")
if not font_path or not Path(font_path).exists():
    font_path = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
if not bold_path or not Path(bold_path).exists():
    bold_path = font_path

def font(size, bold=False):
    return ImageFont.truetype(bold_path if bold else font_path, size,
                              layout_engine=ImageFont.Layout.RAQM)

def center(text, xy, f, fill=(75, 35, 58, 255)):
    draw.text(xy, text, font=f, fill=fill, anchor="mm",
              direction="rtl", language="ar")

elapsed = max(0, (TODAY - LMP).days)
weeks, rem = divmod(elapsed, 7)
remaining = max(0, (EDD - TODAY).days)
progress = min(100.0, max(0.0, elapsed / 280 * 100))

dark = (91, 42, 66, 255)
pink = (194, 67, 119, 255)

center("رحلة الحمل", (768, 72), font(42, True), pink)
center(f"{weeks} أسبوع و {rem} أيام", (768, 160), font(68, True), dark)
center("عمر الحمل التقريبي", (768, 220), font(30, True), pink)

# Keep the information in the upper area, side by side with generous spacing.
center(f"باقي {remaining} يوم", (470, 286), font(34, True), dark)
center("موعد الولادة: 24 أفريل 2027", (1080, 286), font(32, True), dark)

OUT.parent.mkdir(parents=True, exist_ok=True)
im.convert("RGB").save(OUT, "PNG", optimize=True)
print(f"Generated {OUT} for {TODAY}: {weeks}w {rem}d, {remaining} days left, {progress:.1f}%.")
