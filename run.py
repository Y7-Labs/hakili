"""Run the pinned Soma study against a separate localhost server."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import platform
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def request_soma(endpoint, payload):
    entry = {}
    request = Request(endpoint, data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    start = time.monotonic()
    try:
        with urlopen(request, timeout=300) as connection:
            entry["response"] = json.load(connection)
    except HTTPError as exc:
        entry["error"] = f"HTTP {exc.code}"
        entry["body"] = exc.read().decode(errors="replace")
    except (OSError, ValueError) as exc:
        entry["error"] = str(exc)
    entry["seconds"] = time.monotonic() - start
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--runtime", required=True, type=Path, help="Runtime metadata JSON")
    parser.add_argument("--endpoint", default="http://127.0.0.1:8097/v1/chat/completions")
    parser.add_argument("--model", default="soma-1x-lite")
    parser.add_argument("--pid", type=int, help="Linux server PID for process RSS snapshots")
    parser.add_argument("--sample", action="append", help="Restrict to a manifest ID")
    parser.add_argument("--cache", choices=("off", "paired"), default="off")
    args = parser.parse_args()
    manifest = Path("data/manifest.json").read_bytes()
    samples = json.loads(manifest)
    selected = [sample for sample in samples if not args.sample or sample["id"] in args.sample]
    if args.sample and set(args.sample) != {sample["id"] for sample in selected}:
        parser.error("unknown sample ID")
    args.output.mkdir(parents=True)
    (args.output / "manifest.json").write_bytes(manifest)
    metadata = json.loads(args.runtime.read_text())
    system, user = ((Path(".runtime") / f"{role}_prompt.txt").read_text() for role in ("system", "user"))
    write(args.output / "config.json", {
        "runtime": metadata, "endpoint": args.endpoint, "model": args.model,
        "temperature": 0, "max_tokens": 1024, "seed": 226, "system": system, "user": user,
        "host": platform.platform(), "python": platform.python_version(),
        "manifest_sha256": hashlib.sha256(manifest).hexdigest(),
    })
    for sample in selected:
        image = (Path("data") / sample["image"]).read_bytes()
        digest = hashlib.sha256(image).hexdigest()
        if digest != sample["sha256"]:
            raise ValueError(f"Image digest mismatch for {sample['id']}")
        uri = "data:" + sample.get("mime", "image/png") + ";base64," + base64.b64encode(image).decode()
        payload = {
            "model": args.model, "temperature": 0, "max_tokens": 1024, "seed": 226,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": uri}}, {"type": "text", "text": user},
            ]}],
        }
        modes = ("cache-enabled-first", "cache-enabled-repeat") if args.cache == "paired" else ("disabled",)
        for mode in modes:
            payload["cache_prompt"] = args.cache == "paired"
            entry = {"id": sample["id"], "sha256": digest, "cache_mode": mode}
            entry.update(request_soma(args.endpoint, payload))
            if args.pid:
                try:
                    status = Path(f"/proc/{args.pid}/status").read_text().splitlines()
                    entry["rss_kib"] = int(next(line for line in status if line.startswith("VmRSS:")).split()[1])
                except (OSError, StopIteration):
                    pass
            write(args.output / f"{sample['id']}.{mode}.raw.json", entry)
            print(sample["id"], mode, round(entry["seconds"], 2), entry.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
