"""Assemble the shared Pages site from the two producer builds."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
import posixpath
from pathlib import Path
import re
import shutil
import tarfile

from design_kit import publish as publish_design
from onboarding import LANGUAGES, assemble_onboarding, native_landing_languages, return_link

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = b"https://bitwisecook.github.io/"
ROUTES = {
    b"bigip-control-rs/": b"bigip/sdk/",
    b"bigip-report/": b"bigip/report/",
    b"tcl-lsp/bigip-report-generator/": b"bigip/report/bigip-report-generator/",
    b"tcl-lsp/bigip-report-demo/": b"bigip/report/bigip-report-demo/",
}
TEXT_EXTENSIONS = {".html", ".js", ".css", ".json", ".svg", ".xml", ".txt"}
PAGES = {
    "sdk": (
        "index.html",
        "docs/design/layers.html",
        "swift-api/documentation/index.html",
        "python-api/api/bigip_control.Stage.html",
        "kotlin-api/index.html",
    ),
    "report": ("index.html", "bigip-report-generator/index.html", "bigip-report-demo/index.html"),
}


def unpack_sdk(archive, target):
    with tarfile.open(archive, "r:gz") as source:
        for member in source:
            if not (member.isfile() or member.isdir()):
                raise ValueError(f"Unexpected archive member: {member.name}")
            source.extract(member, target, filter="data")


def metadata(directory):
    revision = (directory / "source-revision.txt").read_text().strip()
    if not re.fullmatch(r"[a-f0-9]{64}", revision):
        raise ValueError(f"Invalid source revision for {directory.name}")
    stamp = (directory / "rendered-at.txt").read_text().strip()
    rendered = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    version_file = directory / "version.txt"
    version = version_file.read_text().strip() if version_file.exists() else f"g{revision[:12]}"
    return {"version": version, "rendered_at": rendered.isoformat(), "revision": revision}


def stamp(info):
    date = datetime.fromisoformat(info["rendered_at"]).strftime("%Y-%b-%d %H:%M:%S UTC")
    return f'{escape(info["version"])} · Rendered <time datetime="{info["rendered_at"]}">{date}</time>'


def validate_sdk_onboarding(directory):
    for language in LANGUAGES.values():
        native = directory / language.native
        guide = directory / language.guide
        if not native.is_file():
            raise FileNotFoundError(native)
        source = guide.read_text(encoding="utf-8")
        if f'id="{language.estate_section}"' not in source:
            raise ValueError(f"{guide}: missing estate section {language.estate_section}")


def update_pages(directory, info):
    build_stamp = stamp(info)
    native_entries = native_landing_languages() if directory.name == "sdk" else {}
    for path in directory.rglob("*"):
        if not path.is_file() or path.suffix not in TEXT_EXTENSIONS:
            continue
        data = updated = path.read_bytes()
        for old, new in ROUTES.items():
            updated = updated.replace(CANONICAL + old, CANONICAL + new)
        entry = native_entries.get(path.relative_to(directory).as_posix())
        back_link = ""
        if entry:
            back = posixpath.relpath(directory.parent, path.parent) + "/"
            back_link = return_link(back, entry) + " · "
        marker = b'<footer class="build-stamp">'
        footer = marker + f"{back_link}{build_stamp}</footer>".encode()
        # Report applications already include their own engine stamp.
        is_generated_app = directory.name == "report" and path.parent != directory
        if entry and b'class="build-stamp"' in updated:
            updated = updated.replace(marker, marker + back_link.encode(), 1)
        elif path.suffix == ".html" and not is_generated_app and b'class="build-stamp"' not in updated:
            if b"</body>" in updated:
                start, end = updated.rsplit(b"</body>", 1)
                updated = start + footer + b"</body>" + end
            elif entry or path == directory / "index.html":
                start, delimiter, end = updated.rpartition(b"</html>")
                updated = start + footer + delimiter + end if delimiter else updated + footer
        if data != updated:
            path.write_bytes(updated)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    args.out.mkdir()
    unpack_sdk(args.sdk, args.out / "sdk")
    shutil.copytree(args.report, args.out / "report")
    validate_sdk_onboarding(args.out / "sdk")
    info = {}
    for product, pages in PAGES.items():
        directory = args.out / product
        for page in pages:
            if not (directory / page).is_file():
                raise FileNotFoundError(f"{product}/{page}")
        info[product] = metadata(directory)
        update_pages(directory, info[product])
    info["site"] = {
        "version": f"g{args.revision[:12]}",
        "revision": args.revision,
        "rendered_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    assemble_onboarding(ROOT, args.out, {product: stamp(values) for product, values in info.items()})
    for asset in ("site.css", "language.js"):
        shutil.copyfile(ROOT / asset, args.out / asset)
    publish_design(args.out / "style-guide")
    (args.out / "build-info.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
