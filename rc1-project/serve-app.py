from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import argparse,mimetypes,threading,webbrowser
mimetypes.add_type('text/javascript','.mjs');mimetypes.add_type('application/manifest+json','.webmanifest')
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--host',choices=['127.0.0.1','0.0.0.0'],default='127.0.0.1',help='Use 0.0.0.0 only for an explicitly private forwarded development port');p.add_argument('--legacy',action='store_true');p.add_argument('--open',action='store_true');a=p.parse_args()
base=Path(__file__).resolve().parent;root=base/'dist' if (base/'dist'/'next'/'index.html').is_file() else base
if not (root/'next'/'index.html').is_file():raise SystemExit('Missing next/index.html. Extract full package or run migration/build_rc1.py.')
url=f'http://127.0.0.1:{a.port}/'+('' if a.legacy else 'next/');print('Open '+url+' — Ctrl+C to stop',flush=True)
with ThreadingHTTPServer((a.host,a.port),partial(SimpleHTTPRequestHandler,directory=str(root))) as server:
 if a.open:threading.Timer(.5,lambda:webbrowser.open(url)).start()
 try:server.serve_forever()
 except KeyboardInterrupt:pass
