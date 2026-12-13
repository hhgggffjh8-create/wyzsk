#!/usr/bin/env python3
"""Inventory ZIP source packages without executing or extracting files."""
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MAX_TOTAL = 2 * 1024**3
MAX_FILE = 64 * 1024**2
PATTERN = re.compile(r"(^|/)(\.env(?:\..*)?|id_(?:rsa|ed25519)|credentials(?:\..*)?|secrets?(?:\..*)?|.*\.(?:pem|p12|pfx|jks|keystore))$", re.I)
TEXT_EXT = {".js", ".ts", ".tsx", ".jsx", ".py", ".java", ".kt", ".json", ".toml", ".yaml", ".yml", ".xml", ".properties", ".gradle", ".html", ".sh", ".md"}
SECRET = re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9_-]{32,}")

def inventory(path):
    findings = []
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        total = sum(i.file_size for i in entries)
        if total > MAX_TOTAL:
            return {"archive": path.name, "entries": len(entries), "uncompressed_bytes": total, "status": "manual review: size limit"}
        for i in entries:
            n = i.filename.replace("\\", "/")
            p = PurePosixPath(n)
            mode = i.external_attr >> 16
            reasons = []
            if p.is_absolute() or ".." in p.parts or re.match(r"^[A-Za-z]:", n) or stat.S_ISLNK(mode):
                reasons.append("unsafe path or symlink")
            if PATTERN.search(n):
                reasons.append("sensitive filename")
            if i.file_size > MAX_FILE:
                reasons.append("file exceeds scan limit")
            elif not i.is_dir() and p.suffix.lower() in TEXT_EXT and not (i.flag_bits & 1):
                with z.open(i) as f:
                    if SECRET.search(f.read(MAX_FILE + 1)):
                        reasons.append("possible credential pattern")
            if i.flag_bits & 1:
                reasons.append("encrypted entry")
            if reasons:
                # Avoid printing potentially sensitive filenames or credential values.
                findings.extend(reasons)
        return {"archive": path.name, "entries": len(entries), "uncompressed_bytes": total, "finding_counts": {k: findings.count(k) for k in sorted(set(findings))}, "status": "manual review required"}

if __name__ == "__main__":
    for p in sorted((ROOT / "releases").glob("*.zip")):
        try:
            print(json.dumps(inventory(p), ensure_ascii=False))
        except (OSError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as e:
            print(json.dumps({"archive": p.name, "status": "scan failed", "error": type(e).__name__}))
    print("Inventory only: no extraction, execution, or certification. Review ownership and licenses separately.")
