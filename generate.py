from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = Path(__file__).parent
SOURCE = ROOT / "file_000000002a1c81f6a974c54d5940ac4c.png"
OUT = ROOT / "output" / "pregnancy.png"

LMP = date(2026, 7, 18)
EDD = date(2027, 4, 24)
TODAY = date.today()

if not SOURCE.exists():
    raise SystemExit("Missing original PNG wallpaper in the repository root.")

im = Image.open(SOURCE).convert("RGB").resize((1536, 864), Image.Resampling.LANCZOS)
# Keep the original photograph on the left; refresh the information area on the right.
panel = Image.new("RGBA", im.size, (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
pd.rounded_rectangle((650, 24, 1510, 835), radius=42, fill=(12, 15, 34, 226), outline=(230, 190, 235, 190), width=3)
im = Image.alpha_composite(im.convert("RGBA"), panel)
draw = ImageDraw.Draw(im)

font_path = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
bold_path = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
if not Path(font_path).exists():
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold_path = font_path

def font(size, bold=False):
    return ImageFont.truetype(bold_path if bold else font_path, size, layout_engine=ImageFont.Layout.RAQM)

def center(text, y, f, fill=(255,255,255,255), x=1080):
    draw.text((x, y), text, font=f, fill=fill, anchor="mm", direction="rtl", language="ar")

days = max(0, (TODAY - LMP).days)
weeks, rem = divmod(days, 7)
remaining = max(0, (EDD - TODAY).days)
progress = min(100.0, max(0.0, days / 280 * 100))

pink = (255, 105, 195, 255)
white = (255, 248, 255, 255)
muted = (255, 125, 205, 255)

center("حمل سعيد", 95, font(42, True), pink)
center(f"{weeks} أسبوع و {rem} أيام", 235, font(76, True), white)
center("عمر الحمل التقريبي", 315, font(34, True), muted)

# Two clear information cards
draw.rounded_rectangle((705, 390, 1120, 565), radius=32, fill=(24, 16, 38, 245), outline=(255,105,195,255), width=4)
draw.rounded_rectangle((1140, 390, 1475, 565), radius=32, fill=(24, 16, 38, 245), outline=(255,105,195,255), width=4)
center(f"{remaining} يوم", 465, font(54, True), white, x=910)
center("المتبقي تقريبياً", 525, font(34, True), white, x=910)
center("24 أفريل 2027", 465, font(42, True), white, x=1305)
center("موعد الولادة المتوقع", 525, font(30, True), white, x=1305)

# Progress bar
draw.rounded_rectangle((720, 635, 1465, 690), radius=28, fill=(65, 48, 75, 255), outline=(220,180,220,200), width=2)
fill_w = int(735 * progress / 100)
if fill_w:
    draw.rounded_rectangle((730, 645, 730 + fill_w, 680), radius=18, fill=pink)
center(f"{progress:.1f}%", 735, font(40, True), white, x=1365)
center("نسبة تقدم الحمل التقريبية", 795, font(34, True), white)
center(TODAY.strftime("%d-%m-%Y"), 55, font(25, True), white, x=1390)

OUT.parent.mkdir(parents=True, exist_ok=True)
im.convert("RGB").save(OUT, "PNG", optimize=True)
print(f"Generated {OUT} for {TODAY}: {weeks}w {rem}d, {remaining} days left.")
