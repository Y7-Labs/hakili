"""Local notebook helpers for page preparation and reproducible Soma requests."""
import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from evaluate import score
from run import request_soma, write

ENDPOINT = "http://127.0.0.1:8097/v1/chat/completions"


def prepare(source, page, options):
    if not isinstance(page, int) or page < 1:
        raise ValueError("Page numbers start at 1")
    if source.suffix.lower() == ".pdf":
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "page"
            subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page),
                            "-r", "150", "-singlefile", "-png", str(source), str(output)],
                           check=True)
            original = Image.open(output.with_suffix(".png")).convert("RGB")
    else:
        with Image.open(source) as image:
            image.seek(page - 1)
            original = ImageOps.exif_transpose(image).convert("RGB")
    processed = original.copy()
    if options["long_edge"]:
        processed.thumbnail((options["long_edge"],) * 2)
    if options["grayscale"]:
        processed = ImageOps.grayscale(processed).convert("RGB")
    processed = ImageEnhance.Contrast(processed).enhance(options["contrast"])
    processed = processed.rotate(options["rotation"], resample=Image.Resampling.BICUBIC,
                                 expand=True, fillcolor="white")
    return original, processed


def execute(folder, config, images):
    folder.mkdir(parents=True, exist_ok=False)
    write(folder / "config.json", config)
    for page, image in images.items():
        path = folder / f"page-{page}.png"
        image.save(path)
        data = path.read_bytes()
        payload = {
            "model": "soma-1x-lite", **config["parameters"],
            "messages": [
                {"role": "system", "content": config["system"]},
                {"role": "user", "content": [
                    {"type": "image_url", "image_url": {
                        "url": "data:image/png;base64," + base64.b64encode(data).decode()}},
                    {"type": "text", "text": config["user"]},
                ]},
            ],
        }
        result = request_soma(ENDPOINT, payload)
        result["processed_sha256"] = hashlib.sha256(data).hexdigest()
        if "error" in result:
            result["score"] = {"status": "request_error"}
        else:
            try:
                choice = result["response"]["choices"][0]
                sample = {"reference": config["references"].get(str(page), ""),
                          "characters": config["characters"]}
                if not any(c in sample["reference"] for c in sample["characters"]):
                    sample.pop("characters")
                result["score"] = score(sample, choice["message"]["content"], choice["finish_reason"])
                if str(page) not in config["references"]:
                    for metric in ("cer", "wer", "completeness", "unmatched_word_insertions", "word_substitutions"):
                        result["score"].pop(metric, None)
            except (KeyError, IndexError, TypeError):
                result["score"] = {"status": "malformed"}
        write(folder / f"page-{page}.json", result)
    return folder


def replay(previous, destination):
    config = json.loads((previous / "config.json").read_text())
    images = {}
    for page in config["pages"]:
        data = (previous / f"page-{page}.png").read_bytes()
        record = json.loads((previous / f"page-{page}.json").read_text())
        if hashlib.sha256(data).hexdigest() != record["processed_sha256"]:
            raise ValueError(f"Saved image checksum mismatch on page {page}")
        images[page] = Image.open(io.BytesIO(data)).convert("RGB")
    return execute(destination, config, images)


def overlay(image, raw):
    import re

    marked = image.copy()
    draw = ImageDraw.Draw(marked)
    for label, coordinates in re.findall(r'<block label="([a-z_]+)" box="([0-9 ]+)"', raw):
        values = list(map(int, coordinates.split()))
        if len(values) != 4:
            continue
        x0, y0, x1, y1 = values
        if 0 <= x0 < x1 <= 1000 and 0 <= y0 < y1 <= 1000:
            box = (x0*image.width/1000, y0*image.height/1000,
                   x1*image.width/1000, y1*image.height/1000)
            draw.rectangle(box, outline="red", width=2)
            draw.text(box[:2], label, fill="red", stroke_width=1, stroke_fill="white")
    return marked
