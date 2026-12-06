from pathlib import Path
import json,hashlib,shutil
root=Path(__file__).resolve().parents[1];dist=root/'dist';dest=dist/'next'
manifest=json.loads((root/'audit/M88-m72-file-hashes.json').read_text())
for name,digest in manifest.items():
 p=dist/name
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise SystemExit('M72 compatibility file changed: '+name)
if dest.exists():shutil.rmtree(dest)
shutil.copytree(root/'migration/rc1-next',dest)
files=sorted('./'+p.name for p in dest.iterdir() if p.is_file() and p.name!='sw.js')+sorted('../modules/'+p.name for p in (dist/'modules').glob('engine-*.mjs') if p.name!='engine-lifetimes.mjs')+['../icon-192.png','../icon-512.png']
version=hashlib.sha256(b'ks-next-cache-v2-reload\0'+b''.join(x.encode()+b'\0'+(dest/x).read_bytes() for x in files)).hexdigest()[:20]
(dest/'sw.js').write_text('const PREFIX="ks-next-shell-"+encodeURIComponent(self.registration.scope)+"-";\nconst CACHE=PREFIX+"'+version+'";\nconst FILES='+json.dumps(files)+''';
const URLS=new Set(FILES.map(f=>new URL(f,self.registration.scope).href));
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(new URL(f,self.registration.scope),{cache:'reload'}))))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;const requestURL=new URL(e.request.url),scopeURL=new URL(self.registration.scope),indexURL=new URL('index.html',scopeURL);const target=e.request.mode==='navigate'&&[scopeURL.pathname,indexURL.pathname].includes(requestURL.pathname)?indexURL.href:e.request.url;if(URLS.has(target))e.respondWith(caches.open(CACHE).then(async c=>(await c.match(target))||fetch(e.request)));});
''')
print('M72 preserved:',len(manifest),'files; RC1 entry:',len(list(dest.iterdir())),'files; new SW cache:',len(files))
