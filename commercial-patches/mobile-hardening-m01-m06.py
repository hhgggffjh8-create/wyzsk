"""M01-M06 incremental mobile hardening; applied after first patch, before build."""
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve()
pub=root/'apps/web/public'
def append(path,s):
    with path.open('a',encoding='utf-8') as f:f.write('\n'+s+'\n')
append(pub/'portal.css',r"""
/* M01: eliminate intrinsic-width pressure at the page and editor boundaries. */
@media(max-width:900px),(max-height:550px){
  html,body{width:100%;max-width:100%;min-width:0;overflow-x:hidden}
  .ks-app,.ks-main,.ks-view,.ks-topbar,.ks-footer{min-width:0;max-width:100%}
  .ks-main{width:calc(100% - 28px)}
  .ks-top-actions,.ks-brand,.ks-locale-wrap{min-width:0}
  .ks-topbar{gap:6px}
  .ks-top-actions{gap:6px;flex-shrink:1}
  .ks-top-actions button{max-width:100%;white-space:normal;overflow-wrap:anywhere}
  .ks-project-toolbar,.ks-section-heading,.ks-account-summary,.ks-project-row,.ks-project-actions{min-width:0;max-width:100%;flex-wrap:wrap;overflow-wrap:anywhere}
  .ks-project-row>*,.ks-account-summary>*,.ks-section-heading>*{min-width:0;max-width:100%}
  .ks-project-list,.ks-feature-grid,.ks-plan-grid{min-width:0}
  #ks-view-dashboard:not(.ks-hidden) #ks-editor-shell:not(.ks-hidden){
    width:100%!important;max-width:100%!important;min-width:0!important;
    right:auto!important;left:0!important;box-sizing:border-box;contain:layout paint;
    margin:0!important;padding-inline:0!important;
  }
  #ks-editor-shell .ks-editor-toolbar{width:100%;max-width:100%;min-width:0;flex-wrap:nowrap;box-sizing:border-box}
  #ks-editor-shell #ks-editor-frame{display:block;max-width:100%!important;width:100%!important;min-width:0!important;flex:1 1 0}
}
@media(max-width:380px){
  .ks-topbar{padding-inline:8px}.ks-brand{white-space:normal;overflow-wrap:anywhere;font-size:12px}
  .ks-brand-mark{flex:none}.ks-locale-wrap select{max-width:75px}
  .ks-top-actions .ks-button{padding:7px 8px;font-size:11px}
}
""")
append(pub/'editor-mobile.css',r"""
/* M02-M05: constrain studio dialogs only; preserve authored canvas geometry. */
@media(max-width:900px),(max-height:550px){
  html,body{min-width:0;max-width:100%;overflow-x:hidden}
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal{
    display:flex!important;flex-direction:column!important;gap:0!important;
    width:100%!important;max-width:min(760px,100%)!important;
    max-height:100%!important;min-width:0!important;min-height:0!important;
    overflow:hidden!important;scrollbar-width:thin;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialoghead{
    position:static!important;flex:0 0 auto!important;display:flex!important;align-items:center!important;
    min-width:0!important;max-width:100%!important;white-space:normal!important;
    overflow-wrap:anywhere!important;word-break:break-word;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialoghead .u42dialogclose{
    position:static!important;flex:0 0 44px!important;align-self:flex-start;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialogfoot{
    position:static!important;flex:0 0 auto!important;
    margin:4px 0 0!important;max-height:32dvh!important;overflow:auto!important;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.ks-mobile-dialog-body{
    min-width:0!important;max-width:100%!important;min-height:0!important;
    flex:1 1 auto!important;overflow:auto!important;overscroll-behavior:contain;
    touch-action:pan-x pan-y;scrollbar-width:thin;padding:2px 0 8px;
  }
  #overlay .ks-mobile-dialog-body>.stack{min-width:0;max-width:100%}
  #overlay .ks-mobile-dialog-body .field{min-width:0;max-width:100%}
  #overlay .ks-mobile-dialog-body :is(input:not([type=range]),textarea,select){max-width:100%;min-width:0}
  #overlay .ks-mobile-dialog-body :is(.row,.spread){flex-wrap:wrap;min-width:0}
  #overlay .ks-mobile-dialog-body :is(img,video){max-width:100%;height:auto}
  body>.u42popover{max-width:calc(100vw - 16px)!important;max-height:calc(100dvh - 16px)!important;overflow:auto;overscroll-behavior:contain}
  #overlay .u42dialogclose,#overlay .u42dialogfoot button{touch-action:manipulation}
}
@media(prefers-reduced-motion:reduce){#overlay .modal,#overlay .modalcover{animation:none!important;transition:none!important}}
""")
(pub/'editor-mobile.js').write_text(r"""
;(() => {
  'use strict';
  // Work with the legacy lifecycle instead of replacing its dirty-check and close handlers.
  const overlay=document.querySelector('#overlay');
  if(!overlay)return;
  const mobile=matchMedia('(max-width:900px), (max-height:550px)');
  const reports=[];
  const record=(kind,detail)=>{reports.push({kind,detail,at:Date.now()});if(reports.length>100)reports.shift();};
  const ordinary=()=>Array.from(overlay.querySelectorAll(':scope > .modalcover:not(.u50cover):not(.ws23cover) > .modal'));
  let queued=false;
  function sync(){
    queued=false;
    for(const box of ordinary()){
      // Move the existing body nodes, not clones: preserve listeners, input values, drafts.
      // Apply only to the ordinary modal shape; leave specialist docked workspaces alone.
      const header=box.querySelector(':scope > .u42dialoghead'),footer=box.querySelector(':scope > .u42dialogfoot');
      if(!header||!footer||box.classList.contains('u42workspace'))continue;
      let body=box.querySelector(':scope > .ks-mobile-dialog-body');
      if(mobile.matches&&!body){
        const nodes=[...box.childNodes].filter(n=>n!==header&&n!==footer);
        body=document.createElement('div');body.className='ks-mobile-dialog-body';
        box.insertBefore(body,footer);for(const n of nodes)body.append(n);
      }else if(!mobile.matches&&body){
        for(const n of [...body.childNodes])box.insertBefore(n,body);body.remove();
      }
    }
    if(ordinary().length>1)record('multiple-dialogs',ordinary().length);
    // No automatic dismissal of nonempty windows: their data may be unsaved.
    for(const c of overlay.querySelectorAll(':scope > .modalcover:not(.u50cover):not(.ws23cover)')){
      if(!c.children.length){record('empty-cover-removed',1);c.remove();}
    }
  }
  function schedule(){if(!queued){queued=true;queueMicrotask(sync);}}
  new MutationObserver(schedule).observe(overlay,{childList:true,subtree:true});
  mobile.addEventListener('change',schedule);
  window.addEventListener('resize',schedule,{passive:true});
  // Inspect layout without recording user content. Recovery uses native close handler.
  window.ksMobileDialogs={
    inspect(){
      const result=ordinary().map(b=>{
        const r=b.getBoundingClientRect(),c=b.querySelector('.u42dialogclose')?.getBoundingClientRect();
        return {bounds:{x:r.x,y:r.y,w:r.width,h:r.height},overflow:r.left<-1||r.top<-1||r.right>innerWidth+1||r.bottom>innerHeight+1,closeOutside:!c||c.left<-1||c.top<-1||c.right>innerWidth+1||c.bottom>innerHeight+1};
      });
      return {dialogs:result,covers:overlay.querySelectorAll(':scope > .modalcover').length,events:reports.slice()};
    },
    requestClose(){const b=ordinary().at(-1);if(typeof b?.u42Close==='function'){b.u42Close();return true;}return false;}
  };
  sync();
})();
""",encoding='utf-8')
build=root/'scripts/build-web.mjs'
s=build.read_text(encoding='utf-8')
needle='<script src="./editor-bridge.js"></script></body>'
assert needle in s
s=s.replace(needle,'<script src="./editor-bridge.js"></script><script src="./editor-mobile.js"></script></body>',1)
build.write_text(s,encoding='utf-8')
print('M01-M06 mobile layout, scroll isolation and safe dialog diagnostics applied')
