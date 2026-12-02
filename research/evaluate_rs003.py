"""Evaluate the same held-out images with each Tesseract checkpoint."""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evaluate import edits, normalize

ROOT = Path("data/private/rs003")


def evaluate(degraded=False):
    rows = json.loads((ROOT / "manifest.json").read_text())["samples"]
    tests = [r for r in rows if r["arm"] == "test"]
    suffix = "-degraded" if degraded else ""
    if degraded:
        from PIL import Image, ImageEnhance, ImageFilter
        destination = ROOT / "test-degraded"
        destination.mkdir(exist_ok=True)
        for row in tests:
            source = ROOT / row["image"]
            with Image.open(source) as image:
                transformed = ImageEnhance.Contrast(image.filter(ImageFilter.GaussianBlur(1.2))).enhance(0.55)
                transformed.save(destination / source.name)
    summaries = {}
    observations = {}
    for model in ("fra", "clean-adapt", "augmented-adapt"):
        def recognize(row):
            result = subprocess.run(
                ["tesseract", str(ROOT / row["image"]) if not degraded else str(destination / Path(row["image"]).name), "stdout", "--tessdata-dir", str(ROOT),
                 "-l", model, "--psm", "13"],
                env={**os.environ, "OMP_THREAD_LIMIT": "1"}, capture_output=True, text=True)
            truth = normalize(row["transcription"])
            prediction = normalize(result.stdout) if result.returncode == 0 else ""
            return dict(image=row["image"], shelfmark=row["shelfmark"], truth=truth,
                        prediction=prediction, chars=len(truth),
                        edits=sum(edits(truth, prediction)), words=len(truth.split()),
                        word_edits=sum(edits(truth.split(), prediction.split())),
                        status=result.returncode, error=result.stderr if result.returncode else "")

        with ThreadPoolExecutor(max_workers=4) as pool:
            records = list(pool.map(recognize, tests))
        observations[model] = records
        grouped = defaultdict(list)
        for record in records:
            grouped[record["shelfmark"]].append(record)

        def summary(items):
            valid = [r for r in items if r["status"] == 0]
            return dict(lines=len(items), valid=len(valid), failures=len(items)-len(valid),
                        cer=sum(r["edits"] for r in valid)/sum(r["chars"] for r in valid) if valid else None,
                        wer=sum(r["word_edits"] for r in valid)/sum(r["words"] for r in valid) if valid else None)

        summaries[model] = dict(overall=summary(records),
                                per_shelfmark={k: summary(v) for k, v in grouped.items()})
        (ROOT / f"{model}{suffix}-predictions.json").write_text(json.dumps(records, ensure_ascii=False, indent=2))
    matched = set.intersection(*({r["image"] for r in items if r["status"] == 0}
                                 for items in observations.values()))
    for model, items in observations.items():
        summaries[model]["matched"] = summary([r for r in items if r["image"] in matched])
    (ROOT / f"scores{suffix}.json").write_text(json.dumps(summaries, ensure_ascii=False, indent=2))
    print(json.dumps(summaries, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--degraded", action="store_true")
    evaluate(parser.parse_args().degraded)
