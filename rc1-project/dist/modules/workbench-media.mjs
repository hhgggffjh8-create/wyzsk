// Only release media elements owned by this view. Do not revoke URLs or stop shared streams.
export function releaseWorkbenchMedia(root,onFault=()=>{}){
 const result={frames:0,media:0,errors:0};const step=(kind,fn)=>{try{fn()}catch(e){result.errors++;try{onFault(kind,e)}catch{}}};
 for(const n of root.querySelectorAll?.('iframe')||[]){step('frame',()=>{n.removeAttribute('srcdoc');n.removeAttribute('src');result.frames++})}
 for(const n of root.querySelectorAll?.('audio,video')||[]){step('pause',()=>n.pause());step('detach-stream',()=>{if(n.srcObject)n.srcObject=null});step('clear-media',()=>{n.removeAttribute('src');for(const source of n.querySelectorAll('source'))source.removeAttribute('src');n.load();result.media++})}
 return result
}
