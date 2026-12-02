"""Import the local RS-001 kit and acquire licensed CATMuS line crops."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from zipfile import ZipFile

data = Path(__file__).resolve().parent
CATMUS = [
    ("medieval", "e11965909ba89dea89476f665fc4d8541b0bf7a1", (0, 1)),
    ("modern", "a23ea5136db7512c1d9ef08698aac8335c3e3be0", (12, 13, 0)),
]


def get(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def save(sample, image):
    path = data / sample["image"]
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(image)
    sample["sha256"] = hashlib.sha256(image).hexdigest()
    return sample


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit", type=Path)
    args = parser.parse_args()
    archive_digest = hashlib.sha256(args.kit.read_bytes()).hexdigest()
    with ZipFile(args.kit) as archive:
        rows = json.loads(archive.read("RS-001/manifest.json"))
        for row in rows:
            row["provenance"] = {"source": "Y7 Labs RS-001 user-supplied research kit",
                                 "archive_sha256": archive_digest, "use": "local research"}
            if row["parent"] == "S03":
                row["characters"] = "ɛɔɩʋɓɗŋ"
            if row["variant"] == "clean":
                row["anchors"] = [line.split(" :")[0] for line in row["reference"].splitlines()]
            save(row, archive.read("RS-001/" + row["image"]))
    for dataset, revision, indices in CATMUS:
        repo = f"CATMuS/{dataset}"
        api = f"https://huggingface.co/api/datasets/{repo}"
        if json.loads(get(api))["sha"] != revision:
            raise RuntimeError(f"Viewer source revision has changed: {repo}")
        query = urlencode({"dataset": repo, "config": "default", "split": "test"})
        records = json.loads(get("https://datasets-server.huggingface.co/first-rows?" + query))["rows"]
        for index in indices:
            item = records[index]
            assert item["row_idx"] == index
            value = dict(item["row"])
            image_field = next(key for key, field in value.items() if isinstance(field, dict) and "src" in field)
            image = get(value.pop(image_field)["src"])
            if image.startswith(b"\x89PNG"):
                suffix, mime = "png", "image/png"
            elif image.startswith(b"\xff\xd8"):
                suffix, mime = "jpg", "image/jpeg"
            else:
                suffix, mime = "webp", "image/webp"
            sample_id = f"catmus-{dataset}-{index}"
            variant = "archival-printed-line" if value.get("writing_type") == "printed" else "handwritten-line"
            rows.append(save({
                "id": sample_id, "image": f"samples/{sample_id}.{suffix}", "mime": mime,
                "source": "authentic", "parent": value["shelfmark"], "variant": variant,
                "reference": value.pop("text"), "provenance": {
                    "dataset": repo, "revision": revision, "split": "test", "row": index,
                    "license": "CC-BY-4.0", "source_url": f"https://huggingface.co/datasets/{repo}",
                    "catalog_metadata": value,
                },
            }, image))
    (data / "manifest.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
