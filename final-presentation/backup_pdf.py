"""Portable visual backup and contact sheet; no model or network access.

The PDF is deliberately a rendered-slide backup, not an editable or searchable
replacement for the native PowerPoint. It includes the nine optional viva slides.
"""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

root = Path(__file__).resolve().parent
slides = sorted((root / "previews").glob("slide-*.png"))
assert len(slides) == 23
pdf = canvas.Canvas(str(root / "ClaimVeritas_Final_Presentation.pdf"), pagesize=(960, 540))
pdf.setTitle("ClaimVeritas — Final Agentic AI Presentation")
pdf.setAuthor("ClaimVeritas project team")
for slide in slides:
    pdf.drawImage(ImageReader(str(slide)), 0, 0, width=960, height=540)
    pdf.showPage()
pdf.save()

sheet = Image.new("RGB", (1760, 1638), "#080f17")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("arial.ttf", 16)
for index, slide in enumerate(slides):
    x = 20 + (index % 4) * 435
    y = 12 + (index // 4) * 270
    image = Image.open(slide).convert("RGB")
    image.thumbnail((420, 237))
    sheet.paste(image, (x, y))
    draw.text((x + 5, y + 241), f"{index+1:02d}" + (" · Optional viva" if index >= 14 else ""), font=font, fill="#a3b8c7")
sheet.save(root / "Contact_Sheet.jpg", quality=93)
manifest = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root / "assets").glob("*")) if p.name != "manifest.json"}
(root / "assets/manifest.json").write_bytes(json.dumps(manifest, indent=2).encode("utf-8"))
print("Created 23-page visual PDF backup and contact sheet.")
