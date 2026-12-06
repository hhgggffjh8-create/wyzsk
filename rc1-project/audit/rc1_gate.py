from pathlib import Path
import hashlib,json,re,zipfile,sys
root=Path(__file__).resolve().parents[1];dist=root/'dist';next_=dist/'next';report=[]
def check(name,ok,detail=None):
 report.append({'name':name,'passed':bool(ok),'detail':detail});print(('PASS' if ok else 'FAIL'),name)
manifest=json.loads((root/'audit/M88-m72-file-hashes.json').read_text());check('M72 original dist all preserved',all((dist/f).is_file() and hashlib.sha256((dist/f).read_bytes()).hexdigest()==v for f,v in manifest.items()),len(manifest))
if len(sys.argv)>1:
 with zipfile.ZipFile(sys.argv[1]) as z:
  entries={n.split('/dist/',1)[1]:n for n in z.namelist() if '/dist/' in n and not n.endswith('/')}
  check('M72 original source archive parity',set(entries)==set(manifest) and all(hashlib.sha256(z.read(entries[n])).hexdigest()==h for n,h in manifest.items()),len(entries))
files={p.name:p for p in next_.glob('*.mjs')};graph={n:[] for n in files};missing=[]
for name,p in files.items():
 s=p.read_text()
 for x in re.findall(r'\b(?:from\s+|import\s*\(\s*)[\'\"]([^\'\"]+)[\'\"]',s):
  if not (p.parent/x).is_file():missing.append((name,x))
 for x in re.findall(r'\bfrom\s+[\'\"]\./([^\'\"]+)[\'\"]',s):graph[name].append(x)
check('new entry module references exist',not missing,missing)
visited=set();stack=set();cycles=[]
def visit(n):
 if n in stack:cycles.append(n);return
 if n in visited:return
 stack.add(n)
 for x in graph[n]:visit(x)
 stack.remove(n);visited.add(n)
for n in graph:visit(n)
check('no static local import cycle',not cycles,cycles)
reachable=set()
def reach(n):
 if n in reachable:return
 reachable.add(n)
 for x in graph[n]:reach(x)
reach('main.mjs')
check('startup graph has no engine implementation or legacy boot',not any(n in reachable for n in ['engines.mjs','engine-worker.mjs','samples.mjs','experiments-view.mjs']) and all('vs36-compat' not in files[n].read_text() and '__ksM' not in files[n].read_text() for n in reachable),sorted(reachable))
check('new build exact source copy',all((next_/p.name).read_bytes()==p.read_bytes() for p in (root/'migration/rc1-next').iterdir() if p.is_file()))
check('new entry independent storage key',"knowledge-studio-next-m88" in (next_/'storage.mjs').read_text() and 'wk-package-editor-v1' not in (next_/'storage.mjs').read_text())
sw=(next_/'sw.js').read_text();cache=json.loads(re.search(r'const FILES=(.*?);',sw).group(1));check('PWA cache list files exist and no duplicates',len(cache)==len(set(cache)) and all((next_/f).is_file() for f in cache),len(cache))
check('independent service worker cache prefix', 'ks-next-shell-' in sw and 'scope:"./"' in (next_/'main.mjs').read_text())
(root/'tests/rc1-evidence/quality-report.json').write_text(json.dumps({'checks':report,'staticGraph':graph},indent=2,ensure_ascii=False));sys.exit(any(not x['passed'] for x in report))
