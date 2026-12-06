from pathlib import Path, PurePosixPath
import argparse, hashlib, json, zipfile, shutil
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--if-present',action='store_true')
a=p.parse_args()
src=root/'rc1-import/runtime-ci.zip'
if not src.is_file():
    if a.if_present:
        print('RC1 runtime payload not imported yet.')
        raise SystemExit(0)
    raise SystemExit('Missing rc1-import/runtime-ci.zip')
dest=root/'rc1-project'
if dest.exists():
    raise SystemExit('rc1-project already exists; refusing to overwrite. Move it aside before importing.')
with zipfile.ZipFile(src) as z:
    names=z.namelist()
    if len(names)!=len(set(names)) or len(names)>1500:
        raise SystemExit('Duplicate or too many entries')
    if sum(x.file_size for x in z.infolist())>100*1024*1024:
        raise SystemExit('Package exceeds extraction budget')
    manifest=json.loads(z.read('CI-MANIFEST.json'))
    expected=manifest['files']
    if set(names)!=set(expected)|{'CI-MANIFEST.json'}:
        raise SystemExit('Unexpected archive entries')
    for n,h in expected.items():
        path=PurePosixPath(n)
        if path.is_absolute() or '..' in path.parts or '\\' in n or ':' in n or not path.parts:
            raise SystemExit('Unsafe archive path: '+n)
        if hashlib.sha256(z.read(n)).hexdigest()!=h:
            raise SystemExit('Hash mismatch: '+n)
    try:
        dest.mkdir()
        for n in expected:
            target=dest/n
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(z.read(n))
        (dest/'CI-MANIFEST.json').write_bytes(z.read('CI-MANIFEST.json'))
    except Exception:
        shutil.rmtree(dest,ignore_errors=True)
        raise
print('Imported',len(expected),'verified files; ZIP SHA256',hashlib.sha256(src.read_bytes()).hexdigest())
