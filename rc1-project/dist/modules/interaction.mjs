// Scoped, bounded interaction diagnostics; no global browser API monkey-patching.
export function createInteractionGuard(limit=128){
 let epoch=0,seq=0;const records=[],bindings=new WeakMap();
 const note=(kind,reason)=>{records.push({seq:++seq,kind,reason});if(records.length>limit)records.shift()};
 const advance=()=>++epoch;
 const ticket=()=>epoch;
 const valid=t=>t===epoch;
 function bind(root,current,owner){
  if(!root)return;
  const events=['click','input','change','keydown','pointerdown','submit'];
  for(const n of root.querySelectorAll('input,textarea,select,button,[contenteditable], [role=button]')){
   const prior=bindings.get(n);if(prior){Object.assign(prior,{root,current,owner});continue;}
   const binding={root,current,owner};bindings.set(n,binding);
   for(const type of events)n.addEventListener(type,e=>{if(!n.isConnected||!binding.root.contains(n)||binding.current()!==binding.owner){e.preventDefault();e.stopImmediatePropagation();note('stale-property',type)}},true);
  }
 }
 return Object.freeze({note,advance,ticket,valid,bind,records:()=>records.slice()});
}
