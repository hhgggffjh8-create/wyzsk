#!/usr/bin/env python3
"""Copy a freshly built web runtime into Android, or verify APK asset parity."""
import argparse
import hashlib
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "web" / "dist"
ASSETS = ROOT / "android" / "app" / "src" / "main" / "assets"
FILES = ("index.html", "offline.js", "sw.js", "manifest.webmanifest", "icon-192.png", "icon-512.png")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk", type=Path, help="verify packaged assets against web/dist instead of copying")
    args = parser.parse_args()
    expected = {}
    for name in FILES:
        path = DIST / name
        if not path.is_file() or path.is_symlink():
            parser.error(f"missing regular build output: {path}")
        data = path.read_bytes()
        if not data:
            parser.error(f"empty build output: {path}")
        expected[name] = sha(data)
    if args.apk:
        with zipfile.ZipFile(args.apk) as apk:
            for name, digest in expected.items():
                entry = "assets/" + name
                if apk.namelist().count(entry) != 1 or sha(apk.read(entry)) != digest:
                    raise SystemExit(f"APK asset mismatch: {entry}")
        print(f"PASS: all {len(FILES)} APK web assets match the current web build")
    else:
        ASSETS.mkdir(parents=True, exist_ok=True)
        for name, digest in expected.items():
            target = ASSETS / name
            if target.is_symlink():
                raise SystemExit(f"unexpected symlink: {target}")
            shutil.copyfile(DIST / name, target)
            if sha(target.read_bytes()) != digest:
                raise SystemExit(f"copy mismatch: {name}")
        print(f"PASS: synchronized {len(FILES)} web runtime assets")

if __name__ == "__main__":
    main()
