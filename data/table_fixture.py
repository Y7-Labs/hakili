"""Build a controlled mixed-layout page from explicit text and table labels."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

data = Path(__file__).resolve().parent
manifest = data / "manifest.json"
samples = [item for item in json.loads(manifest.read_text()) if item["id"] != "stock-table"]
rows = [["Article", "Quantité"], ["Cahiers", "24"], ["Stylos", "39"]]
title = "Stock au dépôt"
footer = "Inventaire fictif"
page = Image.new("RGB", (720, 350), "white")
draw = ImageDraw.Draw(page)
font = ImageFont.truetype("DejaVuSans.ttf", 27)
draw.text((45, 25), title, font=font, fill="black")
draw.rectangle((45, 80, 650, 272), outline="black", width=2)
draw.line((405, 80, 405, 272), fill="black", width=2)
for index, (left, right) in enumerate(rows):
    top = 80 + index * 64
    if index:
        draw.line((45, top, 650, top), fill="black", width=2)
    draw.text((62, top + 15), left, font=font, fill="black")
    draw.text((422, top + 15), right, font=font, fill="black")
draw.text((45, 290), footer, font=font, fill="black")
relative = "samples/stock-table.png"
page.save(data / relative)
samples.append({
    "id": "stock-table", "image": relative, "source": "synthetic",
    "parent": "stock-table", "variant": "mixed-layout",
    "reference": "\n".join([title, *(" ".join(row) for row in rows), footer]),
    "expected_tables": [rows], "expected_labels": ["heading", "table", "page_footer"],
    "anchors": [title, "Article", "Cahiers", "Stylos", footer],
    "sha256": hashlib.sha256((data / relative).read_bytes()).hexdigest(),
    "provenance": {"source": "Y7 Labs synthetic fixture", "use": "Hakili evaluation"},
})
manifest.write_text(json.dumps(samples, ensure_ascii=False, indent=2) + "\n")
