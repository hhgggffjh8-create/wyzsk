// VS06: cancellation-safe host animation. State changes never await animation completion.
const ksvMotion=(()=>{const active=new Map(),motionMedia=matchMedia('(prefers-reduced-motion: reduce)');function cancel(node){const a=active.get(node);if(a){active.delete(node);a.cancel()}}
 function play(node,frames,token,easing='cubic-bezier(.2,.7,.2,1)'){
 if(!node?.isConnected)return null;cancel(node);const duration=parseFloat(getComputedStyle(document.documentElement).getPropertyValue(token))||0;if(!duration||motionMedia.matches||typeof node.animate!=='function')return null;
 const a=node.animate(frames,{duration,easing,fill:'none'});active.set(node,a);const owner=rc54Owner(node);owner.own('visual-animation',()=>{if(active.get(node)===a){active.delete(node);a.cancel()}});a.finished.catch(()=>{}).finally(()=>{if(active.get(node)===a)active.delete(node);owner.dispose()});return a;}
 function retarget(node,to,token='--ksv-panel-ms'){const s=getComputedStyle(node);return play(node,[{opacity:s.opacity,transform:s.transform},{opacity:to.opacity,transform:to.transform}],token)}
 function stopAll(){for(const n of [...active.keys()])cancel(n)}
 motionMedia.addEventListener('change',e=>{if(e.matches)stopAll()});
 return Object.freeze({play,cancel,retarget,stopAll,count:()=>active.size});})();
function ksv6Enter(cover,box){if(!cover.isConnected||!box.classList.contains('u42ordinary')||box.classList.contains('u50workbench')||cover.classList.contains('ws23cover'))return;ksvMotion.play(box,[{opacity:.68,transform:'translateY(8px) scale(.99)'},{opacity:1,transform:'none'}],'--ksv-dialog-ms','cubic-bezier(.16,1,.3,1)');}
