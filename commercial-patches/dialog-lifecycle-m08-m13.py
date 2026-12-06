"""M08-M13: preserve legacy focus/docks/transactions; patch generated workspace only."""
import sys,json,re
from pathlib import Path
root=Path(sys.argv[1]).resolve()
pub=root/'apps/web/public'
out=root/'tests/results';out.mkdir(parents=True,exist_ok=True)
order=json.loads((root/'packages/order.json').read_text())
inventory=[]
for name in order:
    p=root/name
    if not p.is_file():continue
    s=p.read_text(encoding='utf-8')
    for m in re.finditer(r"\bmodal\(\s*(?:(['\"])(.*?)\1|([^,\n]{1,100}))",s):
        inventory.append({'source':name,'line':s.count('\n',0,m.start())+1,'titlePrefix':m.group(2),'dynamic':m.group(2) is None})
(out/'dialog-source-inventory.json').write_text(json.dumps({'scope':'Static callsite candidates; dynamic titles and specialist docks require manual/runtime verification','callsites':inventory},ensure_ascii=False,indent=2),encoding='utf-8')
print('Static modal callsite candidates:',len(inventory))

def replace(path,old,new):
    s=path.read_text(encoding='utf-8')
    assert s.count(old)==1,(str(path),old[:100],s.count(old))
    path.write_text(s.replace(old,new,1),encoding='utf-8')

shell=root/'packages/ui/00-legacy-shell.html'
# Existing function delays opening until after browser quota query. Preserve that query,
# but decline to open if user navigated or opened/closed another window meanwhile.
replace(shell,"async function v8StorageDialog(){const body=", "async function v8StorageDialog(){const ksIntent=window.ksDialogLifecycle?.begin('storage');const body=")
replace(shell,"}modal('本机存储与诊断',body,", "}if(ksIntent&&!window.ksDialogLifecycle.valid(ksIntent))return;modal('本机存储与诊断',body,")
replace(shell,"async function im19Studio(c=cont()){if(", "async function im19Studio(c=cont()){const ksIntent=window.ksDialogLifecycle?.begin('image');if(")
replace(shell,"if(pack()!==p||board()!==b||cont()!==c)return;const oldD=", "if(pack()!==p||board()!==b||cont()!==c||(ksIntent&&!window.ksDialogLifecycle.valid(ksIntent)))return;const oldD=")
# Native modal replaces previous cover. Notify intent manager synchronously, including
# synchronous open/close/open cycles that a MutationObserver alone may miss.
replace(shell,"$('#overlay').replaceChildren(cover);ksv5Attach(cover,box,opener);return close", "$('#overlay').replaceChildren(cover);window.ksDialogLifecycle?.changed();ksv5Attach(cover,box,opener);return close")
replace(shell,"const close=()=>{if(cover?.parentNode===$('#overlay'))cover.remove()};const box=", "const close=()=>{if(cover?.parentNode===$('#overlay')){cover.remove();window.ksDialogLifecycle?.changed()}};const box=")
# Existing visual diagnostic already has owner/sequence checks; add same lifecycle token.
p=root/'packages/runtime/211-rc119.js'
replace(p,"async function ks119Open(){const owner=", "async function ks119Open(){const ksIntent=window.ksDialogLifecycle?.begin('visual');const owner=")
replace(p,"if(seq!==ks119OpenSeq||owner!==ks116Owner()||prior!==overlay.lastElementChild)return;", "if(seq!==ks119OpenSeq||owner!==ks116Owner()||prior!==overlay.lastElementChild||(ksIntent&&!window.ksDialogLifecycle.valid(ksIntent)))return;")

(pub/'dialog-lifecycle.js').write_text(r"""
;(() => {
  'use strict';
  const overlay=document.querySelector('#overlay');
  if(!overlay)return;
  const mobile=matchMedia('(max-width:900px), (max-height:550px)');
  let generation=0, seq=0, previous=overlay.lastElementChild;
  const events=[], dirty=new WeakSet();
  const log=(type)=>{events.push({type,at:Date.now()});if(events.length>120)events.shift()};
  const owner=()=>typeof ks116Owner==='function'?ks116Owner():'';
  const changed=()=>{generation++;previous=overlay.lastElementChild};
  const ordinary=()=>overlay.querySelector(':scope > .modalcover:not(.u50cover):not(.ws23cover) > .modal.u42ordinary');
  function begin(label){return {label,seq:++seq,generation,owner:owner(),cover:overlay.lastElementChild}}
  function valid(t){
    const ok=t.seq===seq&&t.generation===generation&&t.owner===owner()&&t.cover===overlay.lastElementChild;
    if(!ok)log('stale-intent-suppressed');return ok;
  }
  function requestClose(){
    const b=ordinary();if(!b)return true;
    if(typeof b.u42Close!=='function'){log('missing-native-close');return false;}
    b.u42Close();return !b.isConnected;
  }
  function guardNavigation(){
    if(!mobile.matches)return true;
    // Use native dirty confirmation and close function; never remove a populated dialog.
    return requestClose();
  }
  for(const name of ['go','enterPack','switchBoard']){
    const original=window[name];if(typeof original!=='function')continue;
    window[name]=function(...args){
      if(name==='go'&&typeof screen!=='undefined'&&args[0]===screen)return original.apply(this,args);
      if(!guardNavigation()){log('navigation-cancelled');return;}
      const before=owner();const result=original.apply(this,args);
      if(owner()!==before){changed();if(typeof u42Dismiss==='function')u42Dismiss();}
      return result;
    }
  }
  overlay.addEventListener('input',e=>{const box=e.target.closest('.modal');if(box)dirty.add(box)},true);
  overlay.addEventListener('change',e=>{const box=e.target.closest('.modal');if(box)dirty.add(box)},true);
  // Block unintended background UI activation (including keyboard / scripted clicks)
  // while a normal modal owns the interaction. Do not block docked workspaces.
  document.addEventListener('click',e=>{
    if(!mobile.matches)return;
    const b=ordinary(),control=e.target.closest?.('button,a[href],input,select,textarea,[role=button],[role=menuitem]');
    if(b&&control&&!overlay.contains(control)){
      e.preventDefault();e.stopImmediatePropagation();log('background-activation-blocked');
    }
  },true);
  function fitPopovers(){
    if(!mobile.matches)return;
    const vv=window.visualViewport;
    const x=vv?.offsetLeft||0,y=vv?.offsetTop||0,w=vv?.width||innerWidth,h=vv?.height||innerHeight;
    for(const n of document.querySelectorAll('body>.u42popover')){
      n.style.maxWidth=Math.max(1,w-16)+'px';n.style.maxHeight=Math.max(1,h-16)+'px';
      const r=n.getBoundingClientRect(),left=Math.max(x+8,Math.min(r.left,x+w-r.width-8)),top=Math.max(y+8,Math.min(r.top,y+h-r.height-8));
      n.style.left=left+'px';n.style.top=top+'px';
    }
  }
  let queued=false;
  function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;fitPopovers();});}
  new MutationObserver(()=>{if(previous!==overlay.lastElementChild)changed();schedule()}).observe(overlay,{childList:true});
  new MutationObserver(schedule).observe(document.body,{childList:true});
  window.addEventListener('resize',schedule,{passive:true});
  window.visualViewport?.addEventListener('resize',schedule,{passive:true});
  window.visualViewport?.addEventListener('scroll',schedule,{passive:true});
  window.ksDialogLifecycle={begin,valid,changed,requestClose,
    hasDraft(){const b=ordinary();return !!b&&dirty.has(b)},
    inspect(){return {generation,ordinary:!!ordinary(),events:events.slice(),layout:window.ksMobileDialogs?.inspect()||null}}
  };
  schedule();
})();
""",encoding='utf-8')
# A portal close hides (rather than destroys) iframe. Preserve native confirmation
# before leaving a mobile ordinary modal, and do not interfere with desktop docks.
replace(pub/'portal.js',"  function closeEditor() {\n", """  function closeEditor() {
    try {
      const controller=$('#ks-editor-frame').contentWindow?.ksDialogLifecycle;
      if(controller && matchMedia('(max-width:900px), (max-height:550px)').matches && !controller.requestClose()) return;
    } catch (error) { console.warn('Editor close check unavailable',error); return; }
""")
with (pub/'editor-mobile.css').open('a',encoding='utf-8') as f:f.write(r"""
/* M11/M12: constrain transient context menu, retain native specialist sizing. */
@media(max-width:900px),(max-height:550px){
  body>.u42popover{box-sizing:border-box;max-width:calc(100vw - 16px)!important;max-height:calc(100dvh - 16px);overflow:auto;overscroll-behavior:contain}
  body>.u42popover [role=menuitem]{min-height:44px;white-space:normal;overflow-wrap:anywhere;touch-action:manipulation}
  #overlay .ks-mobile-dialog-body :is(input,textarea,select):focus{scroll-margin-block:12px}
}
""")
replace(root/'scripts/build-web.mjs','<script src="./editor-mobile.js"></script></body>','<script src="./editor-mobile.js"></script><script src="./dialog-lifecycle.js"></script></body>')
print('M08-M13 guarded known async openers, mobile navigation and popovers; legacy specialist docks unchanged')
