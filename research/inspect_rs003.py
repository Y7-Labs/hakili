"""Inspect RS-003 logs and run saved checkpoints on an image."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path("data/private/rs003")
MODELS = ("fra", "clean-adapt", "augmented-adapt")


def diagnostics(root):
    samples = json.loads((root / "manifest.json").read_text())["samples"]
    runs = {}
    for name in ("clean", "augmented"):
        log = (root / f"{name}-training.log").read_text()
        curves = [dict(updates=int(a), iteration=int(b), samples_seen=int(c),
                       bcer=float(d), bwer=float(e), skip=float(f))
                  for a,b,c,d,e,f in re.findall(
                      r"At iteration (\d+)/(\d+)/(\d+),.*?BCER train=([\d.]+)%, BWER train=([\d.]+)%, skip ratio=([\d.]+)%", log)]
        lines = Counter(re.findall(r"Can't encode transcription: '(.*)' in language", log))
        rows = [row for row in samples if row["arm"] == name and row["transcription"] in lines]
        unmatched = sorted(set(lines) - {row["transcription"] for row in rows})
        runs[name] = dict(curves=curves, rejection_events=sum(lines.values()),
                          distinct_rejected=len(lines), matched_rows=rows, unmatched=unmatched,
                          rejected_with_caret=sum("^" in text for text in lines),
                          other_rejected=sorted(text for text in lines if "^" not in text))
    return runs


def predict(image, root, psm=13):
    if psm not in (6, 7, 11, 13):
        raise ValueError("Use Tesseract page modes 6, 7, 11 or 13")
    result = {}
    for model in MODELS:
        run = subprocess.run(
            ["tesseract", str(image), "stdout", "--tessdata-dir", str(root),
             "-l", model, "--psm", str(psm)], capture_output=True, text=True,
            env={**os.environ, "OMP_THREAD_LIMIT": "1"}, timeout=120)
        result[model] = dict(text=run.stdout.strip(), status=run.returncode, stderr=run.stderr.strip())
    return result


def training_chart(runs):
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (750, 310), "white")
    draw = ImageDraw.Draw(image)
    ymax, ymin = 100, 40
    draw.text((52, 10), "Training BCER / BWER (%)", fill="black")
    for value in range(ymin, ymax+1, 10):
        y = 242 - (value-ymin)*3.4
        draw.line((50,y,705,y), fill="#dddddd")
        draw.text((15,y-6), str(value), fill="black")
    for iteration in (0, 500, 1000, 1500):
        draw.text((50+iteration*0.435,247), str(iteration), fill="black")
    draw.text((310,269),"Trainer iteration counter",fill="black")
    for i, (name,color) in enumerate(zip(("clean","augmented"),("#1565a5","#c24423"))):
        for metric, width in (("bcer",3),("bwer",1)):
            points = [(50+p["iteration"]*0.435,242-(p[metric]-ymin)*3.4)
                      for p in runs[name]["curves"]]
            if len(points)>1:
                draw.line(points,fill=color,width=width)
        draw.text((50+i*175,289),name,fill=color)
    draw.text((415,289),"Thick: BCER | Thin: BWER",fill="black")
    return image


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, nargs="?")
    parser.add_argument("--psm", type=int, default=13)
    args = parser.parse_args()
    data = predict(args.image, ROOT, args.psm) if args.image else diagnostics(ROOT)
    print(json.dumps(data, ensure_ascii=False, indent=2))
