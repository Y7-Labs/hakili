"""Score validated Soma responses while keeping generation failures visible."""
import argparse
import hashlib
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def edits(reference, prediction):
    # Cells retain counts for substitutions, deletions and insertions.
    row = [(0, 0, j) for j in range(len(prediction) + 1)]
    for i, expected in enumerate(reference, 1):
        next_row = [(0, i, 0)]
        for j, actual in enumerate(prediction, 1):
            sub, delete, insert = row[j - 1]
            if expected == actual:
                next_row.append((sub, delete, insert))
                continue
            a, b, c = row[j]
            x, y, z = next_row[-1]
            next_row.append(min((sub + 1, delete, insert), (a, b + 1, c),
                                (x, y, z + 1), key=sum))
        row = next_row
    return row[-1]


LABELS = set("text heading caption footnote page_header page_footer annotation image chart diagram map stamp signature table equation".split())


def score(sample, content, finish_reason):
    if finish_reason != "stop":
        return {"status": "truncated" if finish_reason == "length" else "incomplete"}
    if not isinstance(content, str):
        return {"status": "malformed"}
    blocks = []
    tables = []
    if content.strip() != "[EMPTY PAGE]":
        try:
            # Escape literal ampersands and decode generated HTML entities afterwards.
            from html import unescape
            root = ET.fromstring("<page>" + re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", content) + "</page>")
            if not len(root) or (root.text or "").strip():
                raise ValueError("expected blocks")
            for block in root:
                label = block.attrib["label"]
                x0, y0, x1, y1 = map(int, block.attrib["box"].split())
                if (block.tag != "block" or label not in LABELS or (block.tail or "").strip()
                        or not (0 <= x0 < x1 <= 1000 and 0 <= y0 < y1 <= 1000)
                        or block.find(".//block") is not None):
                    raise ValueError("invalid block")
                if label == "table":
                    table = block.find("table")
                    if (len(block) != 1 or table is None or not len(table)
                            or any(row.tag != "tr" or not len(row) or
                                   any(cell.tag not in {"td", "th"} for cell in row) for row in table)):
                        raise ValueError("invalid table")
                    rows = [[normalize(unescape("".join(cell.itertext()))) for cell in row]
                            for row in block.findall("table/tr")]
                    tables.append(rows)
                    text = " ".join(" ".join(row) for row in rows)
                else:
                    text = "".join(block.itertext())
                blocks.append((label, normalize(unescape(text))))
        except (ET.ParseError, KeyError, ValueError):
            return {"status": "malformed"}
    pred = normalize(" ".join(text for _, text in blocks))
    truth = normalize(sample["reference"])
    chars, words = edits(truth, pred), edits(truth.split(), pred.split())
    result = {
        "status": "valid", "cer": sum(chars) / len(truth) if truth else None,
        "wer": sum(words) / len(truth.split()) if truth else None,
        "completeness": (len(truth) - chars[0] - chars[1]) / len(truth) if truth else None,
        "unmatched_word_insertions": words[2], "word_substitutions": words[0],
        "block_labels": [label for label, _ in blocks], "transcription": pred,
    }
    if sample.get("characters"):
        expected = Counter(c for c in truth if c in sample["characters"])
        result["glyph_recall"] = sum((expected & Counter(pred)).values()) / sum(expected.values())
    if "expected_tables" in sample:
        result["exact_tables"] = tables == sample["expected_tables"]
        result["tables"] = tables
    if "expected_labels" in sample:
        result["exact_label_sequence"] = result["block_labels"] == sample["expected_labels"]
    if "anchors" in sample:
        positions = [pred.find(normalize(anchor)) for anchor in sample["anchors"]]
        result["reading_order"] = (positions == sorted(set(positions))
                                   if all(pos >= 0 for pos in positions) else None)
    return result


def evaluate(manifest, run_dir):
    snapshot = run_dir / "manifest.json"
    payload = (snapshot if snapshot.exists() else manifest).read_bytes()
    expected = json.loads((run_dir / "config.json").read_text())["manifest_sha256"]
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError(f"Manifest hash mismatch for {run_dir}")
    samples = {item["id"]: item for item in json.loads(payload)}
    for path in sorted(run_dir.glob("*.raw.json")):
        entry = json.loads(path.read_text())
        sample = samples[entry["id"]]
        cached = None
        if "error" in entry:
            result = {"status": "request_error"}
        else:
            try:
                response = entry["response"]
                choice = response["choices"][0]
                result = score(sample, choice["message"]["content"], choice["finish_reason"])
                cached = response.get("usage", {}).get("prompt_tokens_details", {}).get("cached_tokens")
            except (KeyError, IndexError, TypeError, AttributeError):
                result = {"status": "malformed"}
        yield {"id": sample["id"], "parent": sample["parent"], "variant": sample["variant"],
               "seconds": entry["seconds"], "cache_mode": entry["cache_mode"],
               "cached_tokens": cached, "rss_kib": entry.get("rss_kib"), **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(list(evaluate(Path("data/manifest.json"), args.run_dir)), ensure_ascii=False, indent=2))
