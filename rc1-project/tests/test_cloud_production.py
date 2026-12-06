"""Full published application HTTP test: no injected storage or Worker, no fake responses."""
from pathlib import Path
import subprocess,sys,json,time,os,urllib.request
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];out=root/'tests/cloud-production';out.mkdir(parents=True,exist_ok=True);port=8765;base=f'http://127.0.0.1:{port}/next/';checks=[];errors=[];failed=[]
server=subprocess.Popen([sys.executable,str(root/'serve-app.py'),'--port',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def report():
 (out/'report.json').write_text(json.dumps({'scope':'Full RC1 actual HTTP entry, real IndexedDB and Worker, offline reload; no injected test adapters','checks':checks,'errors':errors,'failed_requests':failed},ensure_ascii=False,indent=2))
def check(name,ok,detail=None):
 checks.append({'name':name,'passed':bool(ok),'detail':detail});report();print('PASS' if ok else 'FAIL',name,flush=True);assert ok,name
try:
 for i in range(60):
  if server.poll() is not None:raise RuntimeError('HTTP server exited')
  try:
   with urllib.request.urlopen(base,timeout=1) as r:
    if r.status==200:break
  except Exception:time.sleep(.1)
 else:raise RuntimeError('HTTP server readiness failed')
 with sync_playwright() as pw:
  browser=pw.chromium.launch(**({} if os.environ.get('KS_PLAYWRIGHT_MANAGED')=='1' else {'executable_path':os.environ.get('KS_CHROMIUM','/usr/bin/chromium')}),args=['--no-sandbox','--disable-dev-shm-usage'])
  for label,size in [('desktop',{'width':1440,'height':900}),('mobile',{'width':390,'height':844})]:
   ctx=browser.new_context(viewport=size,has_touch=label=='mobile',accept_downloads=True);page=ctx.new_page();page.set_default_timeout(15000);page.on('pageerror',lambda e:errors.append(str(e)));page.on('requestfailed',lambda r:failed.append({'url':r.url,'reason':r.failure}));page.on('dialog',lambda d:d.accept());btn=lambda n:page.get_by_role('button',name=n,exact=True);title='RC1 '+label
   try:
    r=page.goto(base+'index.html',wait_until='domcontentloaded');check(label+' HTTP entry',r and r.status==200);page.get_by_role('textbox',name='新知识包名称').wait_for();check(label+' actual secure origin',page.evaluate('isSecureContext&&!!indexedDB&&!!Worker&&typeof globalThis.state==="undefined"'))
    page.get_by_role('textbox',name='新知识包名称').fill(title);btn('创建知识包').click();page.get_by_role('heading',name=title,exact=True).wait_for();btn('＋ 文字').click();page.get_by_role('textbox',name='容器名称').wait_for();page.get_by_role('textbox',name='文字内容').fill('真实持久化文字');btn('应用属性').click();page.wait_for_function('document.querySelector(".status")?.textContent.includes("已保存")&&document.querySelector("textarea[aria-label=文字内容]")?.value==="真实持久化文字"');page.get_by_text('工作区布局设置',exact=True).click();range_=page.get_by_role('slider',name='结构区宽度');range_.evaluate('(e)=>{e.value=340;e.dispatchEvent(new Event("change",{bubbles:true}))}');page.wait_for_function('document.querySelector(".editor-grid").style.getPropertyValue("--side-width")==="340px"');page.get_by_text('工作区布局设置',exact=True).click();btn('保存工作区布局').click();page.locator('.status').filter(has_text='布局已保存').wait_for();page.reload();page.locator('.pack-card h3').wait_for();check(label+' real database after reload',page.locator('.pack-card h3').inner_text()==title);btn('编辑').click();check(label+' layout automatically restored',page.locator('.editor-grid').evaluate('e=>e.style.getPropertyValue("--side-width")==="340px"'));check(label+' text retained',page.get_by_text('真实持久化文字',exact=True).count()>0);btn('返回知识馆').click()
    with page.expect_download() as dl:btn('导出完整归档').click()
    archive=out/(label+'-native.zip');dl.value.save_as(archive);check(label+' native archive downloaded',archive.stat().st_size>100);page.get_by_label('恢复完整归档',exact=True).set_input_files(archive);page.locator('.status').filter(has_text='已保存').wait_for();check(label+' native archive restore',page.locator('.pack-card h3').inner_text()==title)
    btn('计算实验室').click();select=page.get_by_role('combobox',name='计算引擎');select.wait_for();keys=['graph','events','simulation','scene','render','physics','animation','science','media'] if label=='desktop' else ['graph']
    for key in keys:
     select.select_option(key);btn('加载示例').click();page.get_by_text('示例已加载，尚未创建 Worker。',exact=True).wait_for();btn('运行计算').click();page.get_by_text('Worker 已终止。',exact=False).wait_for();result=json.loads(page.locator('pre.result').inner_text());check(label+' real UI engine '+key,isinstance(result,(dict,list)),{'engine':key});
     if key=='graph':check(label+' graph sample',result['env']['v']==19.6)
    btn('保存实验记录').click();page.locator('.status').filter(has_text='已保存').wait_for();btn('学习记录').click();page.get_by_text('1 条',exact=True).wait_for();check(label+' experiment archived',True)
    page.evaluate('navigator.serviceWorker.ready');page.reload();page.wait_for_function('!!navigator.serviceWorker.controller');check(label+' correct service worker',page.evaluate('navigator.serviceWorker.controller.scriptURL.endsWith("/next/sw.js")'));ctx.set_offline(True);page.goto(base+'index.html?offline=1');page.locator('.pack-card h3').wait_for();check(label+' offline database and UI',page.locator('.pack-card h3').inner_text()==title);btn('计算实验室').click();select=page.get_by_role('combobox',name='计算引擎');select.wait_for();select.select_option('graph');btn('加载示例').click();page.wait_for_function('document.querySelector("textarea").value.includes("wk-graph-v1")');btn('运行计算').click();page.get_by_text('Worker 已终止。',exact=False).wait_for();check(label+' offline real Worker',json.loads(page.locator('pre.result').inner_text())['env']['v']==19.6);page.screenshot(path=str(out/(label+'-offline.png')),full_page=True);ctx.set_offline(False)
   except Exception as e:
    checks.append({'name':label+' production flow','passed':False,'detail':str(e)});report();print('FAIL',label,e,flush=True)
    try:page.screenshot(path=str(out/(label+'-failure.png')),full_page=True)
    except Exception:pass
   finally:ctx.close()
  browser.close()
except Exception as e:checks.append({'name':'production runner','passed':False,'detail':str(e)});print('FAIL',e,flush=True)
finally:
 server.terminate();server.wait(timeout=5)
checks.append({'name':'no uncaught browser errors','passed':not errors,'detail':errors});report();sys.exit(any(not c['passed'] for c in checks))
