"""Convert a legacy package using the shipped VS36 decoder. Requires playwright and Chromium."""
import argparse
import base64
import functools
import http.server
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('destination',type=Path)
p.add_argument('--chromium',default='/usr/bin/chromium')
a=p.parse_args()
dist=Path(__file__).resolve().parents[1]/'dist'
if not (dist/'index.html').exists(): p.error('run npm run build first')
if a.destination.exists(): p.error('destination exists')
if a.source.stat().st_size>129*1024*1024: p.error('source exceeds size limit')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=dist))
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=a.chromium)
    page=browser.new_page()
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    page.evaluate('u89Open()')
    field=page.locator('input[accept*=".kspkg"]')
    field.set_input_files(str(a.source.resolve()))
    data=field.evaluate("""async input => {
        const model=await u89Decode(input.files[0]);
        const result=await u89Encode(model.p,model.rs,model.manifest || model);
        await u89Decode(new File([result.blob],'validated.kspkg'));
        return await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(result.blob)});
    }""")
    with a.destination.open('xb') as f: f.write(base64.b64decode(data,validate=True))
server.shutdown()
