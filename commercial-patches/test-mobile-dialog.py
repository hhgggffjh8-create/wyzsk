"""Real Chromium viewport and modal interaction regression, mock cloud only."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import threading,json,sys
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
out=root/'tests/results';out.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root/'dist')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
def mock(route):
    path=route.request.url.split('/api/',1)[1]
    result={'config':{'configured':True,'paymentProviders':{},'plans':[]},'me':{'user':{'id':'11111111-1111-4111-8111-111111111111','email':'mobile@example.test'}},'projects':{'projects':[]},'billing/status':{'entitlements':{'plan_id':'free'},'subscriptions':[]}}.get(path,{})
    route.fulfill(status=200,content_type='application/json',body=json.dumps(result))
checks=[]
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(args=['--no-sandbox'])
        for w,h in [(320,568),(390,844),(800,360),(360,800),(768,1024),(1440,900)]:
            mobile=w<1000
            page=browser.new_page(viewport={'width':w,'height':h},is_mobile=mobile,has_touch=mobile,service_workers='block')
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('**/api/**',mock)
            page.goto(url,wait_until='networkidle')
            page.locator('#ks-new-project').click()
            page.frame_locator('#ks-editor-frame').locator('#header').wait_for(timeout=20000)
            target=next(f for f in page.frames if '/editor.html?' in f.url)
            target.wait_for_function("typeof window.modal==='function' && window.save?.__ksWrapped===true")
            if mobile:
                frame=page.locator('#ks-editor-frame').bounding_box()
                assert frame['y']>=0 and frame['y']+frame['height']<=h+2,frame
                assert frame['x']>=0 and frame['x']+frame['width']<=w+2,frame
                assert frame['height']>150,frame
                page.locator('#ks-close-editor').evaluate("(n)=>{if(n.getBoundingClientRect().bottom>innerHeight)throw Error('outer close outside viewport')}")
            target.evaluate("() => { document.querySelector('#overlay').replaceChildren(); go('manager'); createPack(); }")
            close=target.locator('#overlay .u42dialogclose')
            close.wait_for(state='visible')
            close.click(timeout=5000)
            assert target.locator('#overlay .modal').count()==0
            # Exercise the same production modal function with long content and real input/action.
            target.evaluate("""() => {
              const body=el('div',{class:'stack'},...Array.from({length:25},(_,i)=>field('测试字段 '+i,el('input',{value:'测试 '+i}))));
              modal('小屏幕弹窗滚动与操作验证',body,[['应用',done=>done()]]);
            }""")
            dialog=target.locator('#overlay .modal')
            dialog.wait_for(state='visible')
            if mobile:
                scroll_body=target.locator('#overlay .ks-mobile-dialog-body')
                scroll_body.wait_for(state='visible')
                dims=dialog.evaluate("""n=>{const r=n.getBoundingClientRect();return {top:r.top,left:r.left,bottom:r.bottom,right:r.right,w:innerWidth,h:innerHeight,scroll:n.scrollHeight,client:n.clientHeight}}""")
                assert dims['top']>=-1 and dims['bottom']<=dims['h']+1 and dims['left']>=-1 and dims['right']<=dims['w']+1,dims
                assert scroll_body.evaluate('n=>n.scrollHeight>n.clientHeight'),dims
                scroll_body.evaluate("n=>n.scrollTop=n.scrollHeight")
                close=target.locator('#overlay .u42dialogclose')
                close.evaluate("""n=>{let r=n.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight+1)throw Error('close hidden after scrolling')}""")
                page.screenshot(path=str(out/f'mobile-dialog-{w}x{h}.png'))
                close.click(timeout=5000)
            else:
                target.locator('#overlay .u42dialogclose').click(timeout=5000)
            assert target.locator('#overlay .modal').count()==0
            assert not errors,errors
            checks.append({'viewport':f'{w}x{h}','status':'pass','realCreateDialog':True,'longDialogClose':True})
            page.close()
        # Exercise actual manager create button repeatedly and use native dialog close.
        page=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
        page.route('**/api/**',mock)
        page.goto(url,wait_until='networkidle')
        page.locator('#ks-new-project').click()
        page.frame_locator('#ks-editor-frame').locator('#header').wait_for(timeout=20000)
        target=next(f for f in page.frames if '/editor.html?' in f.url)
        target.wait_for_function("typeof window.ksMobileDialogs==='object' && window.save?.__ksWrapped===true")
        target.evaluate("() => {document.querySelector('#overlay').replaceChildren();go('manager');}")
        # 100 actual open/close lifecycles; DOM button events are programmatic, not physical touches.
        result=target.evaluate("""async () => {
          const next=()=>new Promise(resolve=>requestAnimationFrame(resolve));
          for(let i=0;i<100;i++){
            createPack();await next();
            const d=ksMobileDialogs.inspect();
            if(d.dialogs.length!==1||d.covers!==1||d.dialogs[0].overflow||d.dialogs[0].closeOutside)throw Error('open '+i+' '+JSON.stringify(d));
            document.querySelector('#overlay .u42dialogclose').click();await next();
            if(ksMobileDialogs.inspect().covers!==0)throw Error('residual cover '+i);
          }
          return {cycles:100,covers:ksMobileDialogs.inspect().covers};
        }""")
        checks.append({'openClose':result,'status':'pass'})
        target.evaluate("createPack()")
        # Keep a real form open across portrait/landscape changes without discarding draft values.
        field=target.locator('#overlay .modal input').first
        field.fill('旋转保留的未保存草稿')
        for i in range(50):
            w,h=(800,360) if i%2==0 else (390,844)
            page.set_viewport_size({'width':w,'height':h})
            page.wait_for_function(f"Math.abs(document.querySelector('#ks-editor-shell').getBoundingClientRect().width-{w})<=2",timeout=5000)
            target.wait_for_function("ksMobileDialogs.inspect().dialogs.length===1 && !ksMobileDialogs.inspect().dialogs[0].overflow && !ksMobileDialogs.inspect().dialogs[0].closeOutside",timeout=5000)
            assert field.input_value()=='旋转保留的未保存草稿'
        # Respect native unsaved confirmation rather than removing it.
        page.once('dialog',lambda d:d.dismiss())
        target.locator('#overlay .u42dialogclose').click()
        assert target.locator('#overlay .modal').count()==1
        page.once('dialog',lambda d:d.accept())
        target.locator('#overlay .u42dialogclose').click()
        assert target.locator('#overlay .modal').count()==0
        checks.append({'orientationChanges':50,'draftPreserved':True,'dirtyCloseConfirmation':True,'status':'pass'})
        # Verify lifecycle tokens and actual delayed storage dialog cancellation.
        result=target.evaluate("""async () => {
          const ctl=window.ksDialogLifecycle;
          if(!ctl)throw Error('lifecycle not loaded');
          const tick=()=>new Promise(r=>requestAnimationFrame(r));
          const a=ctl.begin('first'),b=ctl.begin('second');
          if(ctl.valid(a)||!ctl.valid(b))throw Error('intent ordering');
          createPack();await tick();
          if(ctl.valid(b))throw Error('intent survived opening');
          document.querySelector('#overlay .u42dialogclose').click();await tick();
          const storage=navigator.storage,original=storage.estimate;
          let release;
          try {
            Object.defineProperty(storage,'estimate',{configurable:true,value:()=>new Promise(r=>{release=r})});
            const pending=v8StorageDialog();
            if(!release)throw Error('storage delay not installed');
            createPack();await tick();
            release({usage:0,quota:100000});await pending;
            if(!document.querySelector('#overlay .modal')?.textContent.includes('创建知识包'))throw Error('stale storage dialog replaced current dialog');
            document.querySelector('#overlay .u42dialogclose').click();await tick();
          }finally{Object.defineProperty(storage,'estimate',{configurable:true,value:original});}
          return {intentOrdering:true,openingInvalidation:true,actualDelayedStorageSuppressed:true};
        }""")
        checks.append({'lifecycle':result,'status':'pass'})
        target.evaluate("createPack()")
        field=target.locator('#overlay .modal input').first
        field.fill('返回时保留草稿')
        page.once('dialog',lambda d:d.dismiss())
        page.locator('#ks-close-editor').click(force=True)
        assert target.locator('#overlay .modal').count()==1
        assert field.input_value()=='返回时保留草稿'
        page.once('dialog',lambda d:d.accept())
        page.locator('#ks-close-editor').click(force=True)
        assert target.locator('#overlay .modal').count()==0
        assert page.locator('#ks-editor-shell').is_hidden()
        checks.append({'portalCloseDraftGuard':True,'status':'pass'})
        page.close()
        browser.close()
finally:
    server.shutdown()
    (out/'mobile-dialog-report.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
print(json.dumps(checks,ensure_ascii=False))
