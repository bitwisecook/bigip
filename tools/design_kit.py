"""Sync the approved public assets from a local checkout of the design repository."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "vendor" / "bigip-design"
ASSETS = ("index.html", "guide.css", "tokens.css")


def git(source, *arguments):
    return subprocess.check_output(["git", "-C", str(source), *arguments])


def sync(source, ref):
    revision = git(source, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    assets = {name: git(source, "show", f"{revision}:style-guide/{name}") for name in ASSETS}
    manifest = {
        "revision": revision,
        "files": {name: sha256(data).hexdigest() for name, data in assets.items()},
    }

    directory = BUNDLE / "style-guide"
    directory.mkdir(parents=True, exist_ok=True)
    for name, data in assets.items():
        (directory / name).write_bytes(data)
    (BUNDLE / "source.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Synced BIG-IP design assets at {revision}")


def publish(target):
    manifest = json.loads((BUNDLE / "source.json").read_text(encoding="utf-8"))
    if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", manifest["revision"]):
        raise ValueError("Invalid BIG-IP design revision")
    if set(manifest["files"]) != set(ASSETS):
        raise ValueError("Unexpected BIG-IP design manifest files")

    assets = {name: (BUNDLE / "style-guide" / name).read_bytes() for name in ASSETS}
    for name, data in assets.items():
        if sha256(data).hexdigest() != manifest["files"][name]:
            raise ValueError(f"BIG-IP design asset differs from the pinned release: {name}")

    target.mkdir()
    for name, data in assets.items():
        (target / name).write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local checkout of the private design repository")
    parser.add_argument("ref", help="Design release tag or exact commit")
    args = parser.parse_args()
    sync(args.source, args.ref)


if __name__ == "__main__":
    main()
