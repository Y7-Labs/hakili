"""Fetch and validate the immutable official Soma model revision."""
import hashlib
import json
from pathlib import Path
import shutil

from huggingface_hub import hf_hub_download

config = json.loads(Path("runtime/model.json").read_text())
destination = Path(".runtime")
destination.mkdir(exist_ok=True)
checksums = {item["name"]: item["sha256"] for item in config["weights"]}
for name in [*checksums, "system_prompt.txt", "user_prompt.txt"]:
    cached = Path(hf_hub_download(config["repo"], name, revision=config["revision"]))
    with cached.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if name in checksums and digest != checksums[name]:
        raise ValueError(f"Weight checksum mismatch: {name}")
    shutil.copyfile(cached, destination / name)
    print(name, digest)
