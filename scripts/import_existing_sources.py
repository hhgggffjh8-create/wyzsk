#!/usr/bin/env python3
"""Import the existing source archives without executing their contents.

Run on a clean branch. No raw credential values are printed.
"""
from pathlib import Path, PurePosixPath
import collections
import hashlib
import json
import os
import re
import stat
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "releases"
SOURCES = {
    "Knowledge-Studio-Web-Source.zip": "web",
    "Knowledge-Studio-Android-Source.zip": "android",
    "Knowledge-Studio-Server.zip": "server",
}
MAX_FILE = 64 * 1024 * 1024
MAX_TOTAL = 250 * 1024 * 1024
SENSITIVE = re.compile(r"(^|/)(?:\.env(?:\..*)?|id_(?:rsa|ed25519)|credentials(?:\..*)?|secrets?(?:\..*)?|.*\.(?:pem|p12|pfx|jks|keystore))$", re.I)
TOKEN = re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk-(?:proj-)?[A-Za-z0-9_-]{32,}|AIza[A-Za-z0-9_-]{35}|xox[baprs]-[A-Za-z0-9-]{16,}")
LICENSE_NAME = re.compile(r"(^|/)(?:license|licence|copying|notice)(?:[._-][^/]*)?$", re.I)

def validated_entries(z):
    seen = set()
    total = 0
    for i in z.infolist():
        name = i.filename
        p = PurePosixPath(name)
        if not name or "\\" in name or p.is_absolute() or ".." in p.parts or re.match(r"^[A-Za-z]:", name):
            raise ValueError("unsafe archive path")
        if stat.S_ISLNK(i.external_attr >> 16) or i.flag_bits & 1:
            raise ValueError("symlink or encrypted file")
        if i.is_dir():
            continue
        folded = str(p).casefold()
        if folded in seen:
            raise ValueError("duplicate or case-colliding archive path")
        seen.add(folded)
        total += i.file_size
        if i.file_size > MAX_FILE or total > MAX_TOTAL:
            raise ValueError("archive size exceeds import limits")
        yield i, p

def scan_archive(path, target=None):
    counts = collections.Counter()
    licenses = []
    findings = []
    env_examples = []
    output = []
    with zipfile.ZipFile(path) as z:
        for i,p in validated_entries(z):
            counts[p.parts[0]] += 1
            s = str(p)
            if LICENSE_NAME.search(s):
                licenses.append(s)
            if SENSITIVE.search(s):
                if p.name == ".env.example":
                    raw = z.read(i)
                    env_examples.append({"path": s, "keys": re.findall(r"(?m)^\s*([A-Z][A-Z0-9_]*)\s*=", raw.decode("utf-8", errors="replace")), "known_token_pattern": bool(TOKEN.search(raw))})
                    if TOKEN.search(raw):
                        findings.append({"path": s, "reason": "possible credential pattern"})
                    # Do not copy original example values into the readable source tree.
                    continue
                findings.append({"path": s, "reason": "sensitive filename; not imported"})
                continue
            if target is not None:
                raw = z.read(i)
                if TOKEN.search(raw):
                    findings.append({"path": s, "reason": "possible credential pattern; not imported"})
                    continue
                # Source archives may include generated runtime assets, test fixtures, and wrapper binaries.
                output.append((ROOT / target / Path(*p.parts), raw, i.external_attr >> 16))
    print(json.dumps({"archive": path.name, "top_level_counts": dict(counts), "license_files": licenses, "env_examples": env_examples, "findings": findings, "selected_files": len(output)}, ensure_ascii=False))
    return output, findings

def main():
    all_files = []
    all_findings = []
    for archive,target in SOURCES.items():
        if (ROOT / target).exists():
            raise RuntimeError(f"target already exists: {target}; use a clean migration branch")
        files, findings = scan_archive(RELEASES / archive, target)
        all_files.extend(files)
        all_findings.extend(findings)
    # Combined archive remains available as the original historical distribution.
    # Inventory it without making its generated/duplicate content part of the new tree.
    _, full_findings = scan_archive(RELEASES / "Knowledge-Studio-Full-Source.zip")
    all_findings.extend(full_findings)
    if all_findings:
        raise RuntimeError("possible sensitive content detected; review before publishing source files")
    for path, raw, mode in all_files:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        if path.name == "gradlew" or mode & stat.S_IXUSR:
            path.chmod(0o755)
    print(f"Imported {len(all_files)} files; original artifacts unchanged.")
    # Report the relevant source configuration syntax, not any actual tokens.
    server = ROOT / "server" / "server.py"
    if server.is_file():
        for n, line in enumerate(server.read_text(encoding="utf-8").splitlines(), 1):
            if "KS_USERS" in line and not TOKEN.search(line.encode()):
                print("Server config reference line", n, line[:350])
    for path in [ROOT/"web"/"package.json", ROOT/"web"/"apps"/"web"/"vite.config.ts", ROOT/"android"/"app"/"build.gradle.kts"]:
        if path.is_file():
            print("Verified source path:", path.relative_to(ROOT))
    print("Limited automated screening only; ownership and third-party licenses still require review.")

if __name__ == "__main__":
    main()
