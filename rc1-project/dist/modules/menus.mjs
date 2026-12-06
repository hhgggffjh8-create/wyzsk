// M8: one owner for registered transient menus. Dialogs and persistent panels
// are deliberately outside this contract; callers close menus before opening them.
export function createMenuController(doc=document){
 let active=null,observer=null;
 const inside=(node,target)=>!!node&&!!target&&node.contains(target);
 function close(kind=null,restoreFocus=false){
  const entry=active;if(!entry||(kind&&entry.kind!==kind))return false;
  active=null;observer?.disconnect();observer=null;
  entry.element.remove();
  if(entry.owner){entry.owner.setAttribute('aria-expanded','false');entry.owner.removeAttribute('aria-controls');}
  entry.onClose?.();
  if(restoreFocus&&entry.owner?.isConnected)entry.owner.focus({preventScroll:true});
  return true;
 }
 function open({kind,element,owner=null,onClose}){
  close();active={kind,element,owner,onClose};
  if(owner){owner.setAttribute('aria-expanded','true');owner.setAttribute('aria-controls',element.id||`ks-menu-${kind}`);element.id=owner.getAttribute('aria-controls');}
  observer=new MutationObserver(()=>{if(active&&(!active.element.isConnected||(active.owner&&!active.owner.isConnected)))close()});
  observer.observe(doc.body,{childList:true,subtree:true});
 }
 function pointer(e){if(active&&!inside(active.element,e.target)&&!inside(active.owner,e.target))close()}
 function click(e){if(!active||inside(active.element,e.target))return;if(inside(active.owner,e.target)){e.preventDefault();e.stopImmediatePropagation();close();return}close()}
 function isOwner(kind,owner){return !!active&&active.kind===kind&&active.owner===owner}
 function snapshot(){return active?{kind:active.kind,connected:active.element.isConnected,ownerConnected:active.owner?active.owner.isConnected:null}:null}
 // Registered before compatibility runtime: dismiss the active menu before legacy Escape handlers redraw layout.
 doc.defaultView.addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.isComposing&&close(null,true)){e.preventDefault();e.stopImmediatePropagation();}},true);
 return Object.freeze({open,close,pointer,click,isOwner,snapshot});
}

export const sharedMenus=createMenuController();
