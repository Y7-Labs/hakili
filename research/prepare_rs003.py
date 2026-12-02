"""Prepare fixed-budget French handwriting adaptation and held-out evaluation."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import unicodedata

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path("data/private/rs003")
REVISION = "a23ea5136db7512c1d9ef08698aac8335c3e3be0"
SEED = 226


def select(split, count, limit):
    tree = json.loads((ROOT / f"{split}-tree.json").read_text())
    sources = sorted((x for x in tree if "L<fra>" in x["path"] and "T<handwritten>" in x["path"]),
                     key=lambda x: (x["size"], x["path"]))[:count]
    records = []
    for item in sources:
        source = item["path"]
        path = hf_hub_download("CATMuS/modern", source, repo_type="dataset", revision=REVISION)
        rows = pq.read_table(path, columns=["im", "text", "shelfmark"]).to_pylist()
        indices = random.Random(SEED).sample(range(len(rows)), min(len(rows), limit))
        for index in indices:
            row = rows[index]
            truth = " ".join(unicodedata.normalize("NFC", row["text"] or "").split())
            if truth and row["im"] and row["im"]["bytes"]:
                records.append((source, index, row["shelfmark"], truth, row["im"]["bytes"]))
    return records


def prepare():
    config = ROOT / "configs/lstm.train"
    if not config.is_file():
        config.parent.mkdir(exist_ok=True)
        shutil.copyfile(Path(os.environ.get("TESSDATA_SOURCE", "/usr/share/tesseract-ocr/5/tessdata")) / "configs/lstm.train", config)
    training, test = select("train", 8, 150), select("test", 4, 100)
    assert not {r[2] for r in training} & {r[2] for r in test}
    assert not {hashlib.sha256(r[4]).digest() for r in training} & {hashlib.sha256(r[4]).digest() for r in test}
    manifest = []
    jobs = []
    for cohort, samples in (("train", training), ("test", test)):
        for idx, (source, row, shelfmark, truth, data) in enumerate(samples):
            image = Image.open(io.BytesIO(data)).convert("L")
            image = image.resize((round(image.width * 64 / image.height), 64), Image.Resampling.LANCZOS)
            for arm in (("clean", "augmented") if cohort == "train" else ("test",)):
                current = image
                if arm == "augmented" and idx % 2 == 0:
                    current = ImageEnhance.Contrast(image.filter(ImageFilter.GaussianBlur(1.2))).enhance(0.55)
                path = ROOT / arm / f"{idx:05d}.png"
                path.parent.mkdir(exist_ok=True)
                current.save(path)
                path.with_suffix(".gt.txt").write_text(truth + "\n")
                if cohort == "train":
                    clusters = []
                    for char in truth:
                        if unicodedata.combining(char) and clusters:
                            clusters[-1] += char
                        else:
                            clusters.append(char)
                    bounds = f" 0 0 {current.width} {current.height} 0\n"
                    path.with_suffix(".box").write_text("".join(c + bounds for c in [*clusters, "\t"]))
                    jobs.append(path)
                manifest.append(dict(arm=arm, source=source, row=row, shelfmark=shelfmark,
                                     image=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                     transcription=truth))
    (ROOT / "manifest.json").write_text(json.dumps(dict(revision=REVISION, seed=SEED, samples=manifest), ensure_ascii=False, indent=2))

    def convert(path):
        process = subprocess.run(
            ["tesseract", str(path), str(path.with_suffix("")), "--tessdata-dir", str(ROOT),
             "-l", "fra", "--psm", "13", "lstm.train"], capture_output=True,
            env={**os.environ, "OMP_THREAD_LIMIT": "1"})
        return path.with_suffix(".lstmf").is_file() and process.returncode == 0

    with ThreadPoolExecutor(max_workers=4) as pool:
        succeeded = {p for p, ok in zip(jobs, pool.map(convert, jobs)) if ok}
    common = sorted(p.name for p in succeeded if p.parent.name == "clean"
                    and (ROOT / "augmented" / p.name) in succeeded)
    assert len(common) >= 500, len(common)
    random.Random(SEED).shuffle(common)
    for arm in ("clean", "augmented"):
        (ROOT / f"{arm}.list").write_text("".join(f"{ROOT}/{arm}/{Path(name).stem}.lstmf\n" for name in common))
    print("Matched training lines:", len(common), "held-out:", len(test), flush=True)


if __name__ == "__main__":
    prepare()
