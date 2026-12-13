#!/usr/bin/env python3
"""Check published artifacts without executing or extracting them."""
import hashlib
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "releases"

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def unsafe_name(name):
    p = PurePosixPath(name.replace("\\", "/"))
    return p.is_absolute() or ".." in p.parts or bool(re.match(r"^[A-Za-z]:", name))

class Scripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.count = 0
    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.count += 1

def main():
    errors = []
    declared = set()
    for line in (RELEASES / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        m = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?([^/\\]+)", line)
        if not m:
            errors.append("Invalid checksum entry")
            continue
        expected, name = m.groups()
        if name in declared or name in {".", ".."}:
            errors.append("Duplicate or unsafe artifact name")
            continue
        declared.add(name)
        p = RELEASES / name
        if not p.is_file() or digest(p) != expected.lower():
            errors.append(f"Missing or checksum mismatch: {name}")
            continue
        if p.suffix.lower() in {".zip", ".apk"}:
            try:
                with zipfile.ZipFile(p) as z:
                    if any(unsafe_name(i.filename) for i in z.infolist()):
                        errors.append(f"Unsafe archive paths: {name}")
                    if z.testzip() is not None:
                        errors.append(f"Archive CRC mismatch: {name}")
            except (OSError, zipfile.BadZipFile, RuntimeError) as e:
                errors.append(f"Archive read failure: {name}: {type(e).__name__}")
        print(f"Checked: {name}")
    actual = {p.name for p in RELEASES.iterdir() if p.is_file()} - {"SHA256SUMS.txt"}
    if actual != declared or not declared:
        errors.append("Checksum manifest does not cover exactly the release files")
    html = RELEASES / "Knowledge-Package-Editor-V1.0-VS36-candidate.html"
    if html.is_file():
        parser = Scripts()
        parser.feed(html.read_text(encoding="utf-8"))
        if parser.count == 0:
            errors.append("No script elements in editor candidate")
        print(f"Editor inline/static script element count: {parser.count}")
    for error in errors:
        print(error, file=sys.stderr)
    print("Static artifact checks only; not a functional or security test.")
    return int(bool(errors))

if __name__ == "__main__":
    sys.exit(main())
