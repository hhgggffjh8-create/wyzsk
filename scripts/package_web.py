#!/usr/bin/env python3
"""Package the current web build and its rebuildable source, not the working tree."""
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
BUILD = WEB / "dist"
OUTPUT = ROOT / "dist"
NOTICES = {"LICENSE", "THIRD_PARTY_NOTICES.md"}
STATIC = {"icon-192.png", "icon-512.png", "manifest.webmanifest"}
RUNTIME = STATIC | {"index.html", "offline.js", "sw.js"}
SOURCE = NOTICES | {
    "web/README.md", "web/package.json", "web/package-lock.json",
    "web/apps/web/entry.ts", "web/apps/web/vite.config.ts",
    "web/examples/sample.kspkg", "web/migrations/convert.py",
    "web/packages/order.json", "web/packages/sync/client.ts",
    "web/packages/platform-contract/capabilities.ts",
    "docs/architecture.md", "docs/knowledge-package-format.md", "docs/verification.md",
    "tests/browser_smoke.py", "tests/package_transfer.py", "tests/study_resume.py",
    "docs/roadmap.md", "tests/study_targets.py", "scripts/package_web.py",
} | {"web/apps/web/public/" + name for name in STATIC}


def read(path):
    if path.resolve() != path or not path.is_file() or not path.stat().st_size:
        raise SystemExit(f"Expected a non-empty regular file without symlinks: {path}")
    return path.read_bytes()


def source_files():
    order = json.loads(read(WEB / "packages/order.json"))
    if not isinstance(order, list) or not order:
        raise SystemExit("Empty or invalid web module order")
    files = SOURCE.copy()
    for name in order:
        if not isinstance(name, str) or not re.fullmatch(r"packages/[\w-]+/[\w-]+\.(js|ts|html)", name):
            raise SystemExit("Unexpected path in web module order")
        files.add("web/" + name)
    return files


def package(path, root, names):
    # Fixed member order and timestamps; do not walk local data or build directories.
    payload = BytesIO()
    with ZipFile(payload, "w") as archive:
        for name in sorted(names):
            archive.writestr(ZipInfo(name), read(root / name), compress_type=ZIP_DEFLATED)
    path.write_bytes(payload.getvalue())
    with ZipFile(path) as archive:
        if archive.namelist() != sorted(names):
            raise SystemExit(f"Unexpected archive members: {path.name}")
        for name in names:
            if archive.read(name) != read(root / name):
                raise SystemExit(f"Content mismatch: {path.name}/{name}")
    print(f"PASS: {path.name}: verified {len(names)} files byte for byte")


def main():
    if {p.name for p in BUILD.iterdir()} != RUNTIME | NOTICES:
        raise SystemExit("Unexpected web/dist contents; run npm --prefix web run build")
    for name in NOTICES | STATIC:
        original = ROOT / name if name in NOTICES else WEB / "apps/web/public" / name
        if read(BUILD / name) != read(original):
            raise SystemExit(f"Web build differs from original: {name}")
    if OUTPUT.is_symlink():
        raise SystemExit("Refusing symlinked output directory")
    OUTPUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        production = Path(tmp) / "Knowledge-Studio-Web-Production.zip"
        source = Path(tmp) / "Knowledge-Studio-Web-Source.zip"
        package(production, BUILD, RUNTIME | NOTICES)
        package(source, ROOT, source_files())
        for path in (production, source):
            path.replace(OUTPUT / path.name)


if __name__ == "__main__":
    main()
