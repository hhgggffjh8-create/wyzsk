"""Apply mobile viewport/dialog hardening after exact candidate reconstruction.
Original baseline files are untouched; changes apply to the generated workspace.
"""
from pathlib import Path
import sys

root=Path(sys.argv[1]).resolve()
public=root/'apps/web/public'
portal_css=r"""
/* Mobile editor viewport: keep the outer toolbar and iframe in the visible screen. */
@media (max-width:900px), (max-height:550px) {
  body:has(#ks-view-dashboard:not(.ks-hidden) #ks-editor-shell:not(.ks-hidden)) {
    overflow:hidden; overscroll-behavior:none;
  }
  #ks-view-dashboard:not(.ks-hidden) #ks-editor-shell:not(.ks-hidden) {
    position:fixed; z-index:100; left:0; right:0;
    top:var(--ks-visible-top,0px); bottom:auto;
    height:100vh; height:var(--ks-visible-height,100dvh);
    margin:0; border:0; border-radius:0;
    display:flex; flex-direction:column; min-height:0; overflow:hidden;
    padding-left:env(safe-area-inset-left); padding-right:env(safe-area-inset-right);
    padding-bottom:env(safe-area-inset-bottom);
  }
  #ks-editor-shell .ks-editor-toolbar {
    flex:0 0 auto; min-width:0; padding:6px 10px;
    padding-top:max(6px,env(safe-area-inset-top)); align-items:center;
  }
  #ks-editor-shell .ks-editor-toolbar>div {min-width:0; flex:1; gap:3px;}
  #ks-editor-title,#ks-cloud-status {overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:100%;}
  #ks-close-editor {flex:none; min-height:40px; max-width:46%; white-space:normal;}
  #ks-editor-shell #ks-editor-frame {flex:1 1 0;min-height:0!important;height:0!important;width:100%;min-width:0;}
}
@media(max-height:420px) {
  #ks-editor-shell .ks-editor-toolbar>div {flex-direction:row;align-items:center;}
  #ks-editor-shell .ks-editor-toolbar {padding-bottom:3px;}
  #ks-close-editor {min-height:36px;}
}
"""
editor_css=r"""
/* Scope to overlay dialogs, never to authored content or docked desktop tools. */
@media(max-width:900px),(max-height:550px) {
  #overlay>.modalcover:not(.u50cover):not(.ws23cover) {
    position:fixed!important; inset:0!important; width:100%!important; height:100dvh!important;
    box-sizing:border-box!important; display:grid!important; place-items:center!important;
    grid-template-columns:minmax(0,1fr)!important; grid-template-rows:minmax(0,1fr)!important;
    padding:max(6px,env(safe-area-inset-top)) max(6px,env(safe-area-inset-right)) max(6px,env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left))!important;
    overflow:hidden!important; overscroll-behavior:contain;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal {
    position:relative!important; inset:auto!important; transform:none!important;
    box-sizing:border-box!important; min-width:0!important; width:100%!important; max-width:760px!important;
    min-height:0!important; height:auto!important; max-height:100%!important;
    margin:0!important; padding:0 10px!important; border-radius:12px!important;
    overflow:auto!important; overscroll-behavior:contain; scroll-padding:56px 0 60px;
    overflow-wrap:anywhere;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialoghead {
    position:sticky!important;top:0!important;z-index:40!important;flex:none!important;
    min-width:0!important;min-height:44px!important;gap:6px!important;
    padding:4px 0!important;margin:0 0 6px!important;
    overflow-wrap:anywhere;font-size:clamp(14px,3.8vw,18px)!important;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialoghead .u42dialogclose {
    flex:0 0 44px!important;width:44px!important;min-width:44px!important;
    min-height:44px!important;height:44px!important;margin-left:auto!important;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialogfoot {
    position:sticky!important;bottom:0!important;z-index:35!important;
    flex:none!important;display:flex!important;flex-wrap:wrap!important;
    justify-content:flex-end;align-items:center;gap:4px!important;
    max-height:35dvh;overflow:auto;overscroll-behavior:contain;
    padding:4px 0!important;margin:6px 0 0!important;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialogfoot button {
    min-height:40px!important;max-width:100%;white-space:normal;overflow-wrap:anywhere;
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>:not(.u42dialoghead):not(.u42dialogfoot) {
    min-width:0;max-width:100%; 
  }
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal :is(input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=color]),textarea,select) {
    max-width:100%;min-width:0;font-size:16px!important;
  }
}
@media(max-height:420px){
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialoghead {min-height:36px!important;padding:2px 0!important;}
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialoghead .u42dialogclose {height:40px!important;min-height:40px!important;}
  #overlay>.modalcover:not(.u50cover):not(.ws23cover)>.modal>.u42dialogfoot button {min-height:34px!important;}
}
"""
viewport_js=r"""
;(() => {
  const sync=()=>{
    const vv=window.visualViewport, style=document.documentElement.style;
    if(vv && Math.abs(vv.scale-1)<0.01){
      style.setProperty('--ks-visible-height',Math.round(vv.height)+'px');
      style.setProperty('--ks-visible-top',Math.round(vv.offsetTop)+'px');
    } else {
      style.removeProperty('--ks-visible-height');
      style.removeProperty('--ks-visible-top');
    }
  };
  window.addEventListener('resize',sync,{passive:true});
  window.visualViewport?.addEventListener('resize',sync,{passive:true});
  window.visualViewport?.addEventListener('scroll',sync,{passive:true});
  sync();
})();
"""
def append_once(path, fragment, marker):
    old=path.read_text(encoding='utf-8')
    if marker not in old: path.write_text(old+'\n'+fragment,encoding='utf-8')

append_once(public/'portal.css', portal_css,'Mobile editor viewport:')
append_once(public/'portal.js',viewport_js,"--ks-visible-height")
(public/'editor-mobile.css').write_text(editor_css,encoding='utf-8')
build=root/'scripts/build-web.mjs'
code=build.read_text(encoding='utf-8')
needle=".replace('<body>',"
assert needle in code
if 'editor-mobile.css' not in code:
    code=code.replace(needle, """.replace('</head>', '<link rel="stylesheet" href="./editor-mobile.css"></head>')
  """+needle,1)
    build.write_text(code,encoding='utf-8')
print('Applied mobile viewport and dialog improvements')
