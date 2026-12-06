import {releaseWorkbenchMedia} from './workbench-media.mjs';
import {runScopedImport,readScopedDataURL} from './scoped-imports.mjs';
// Asynchronous UI entrypoint. Only literal imports; no network code injection.
export function createWorkbenchLauncher(loaders,{onFault=()=>{}}={}){
 const records=new Map(Object.entries(loaders).map(([id,load])=>[id,{load,status:'idle',promise:null,attempts:0}]));
 let epoch=0,pending=null;
 function invalidate(){epoch++;pending=null}
 function fault(id,e){try{onFault(id,e)}catch{}}
 function load(id){const r=records.get(id);if(!r)throw Error('Unknown workbench: '+id);if(!r.promise){r.status='loading';r.attempts++;r.promise=Promise.resolve().then(r.load).then(m=>{if(typeof m.mount!=='function')throw Error('Invalid workbench module: '+id);r.status='ready';return m}).catch(e=>{r.status='failed';r.promise=null;throw e})}return r.promise}
 async function open(id,mount,allowed=()=>true){if(!allowed())return false;const ticket=++epoch;pending={id,ticket};try{const m=await load(id);if(ticket!==epoch||!allowed())return false;pending=null;try{mount(m);return true}catch(e){fault(id,e);return false}}catch(e){if(ticket===epoch)fault(id,e);return false}finally{if(pending?.ticket===ticket)pending=null}}
 return Object.freeze({open,invalidate,inspect:()=>({pending:pending?.id??null,modules:[...records].map(([id,r])=>({id,status:r.status,attempts:r.attempts}))})});
}
// Explicit live view ports. Mount-time values are fetched only after dynamic import.
export function mountWorkbench(module,ports,{scopeFor,onCleanupFault=()=>{},schedule}){
 let root=null,scope=null,baseline,closeView=null;
 const live=()=>!!root?.isConnected&&!!scope?.live();
 const requireLive=()=>{if(!live())throw Error('工作台已关闭，旧操作已取消')};
 const view={...ports,runImport(key,read,parse,commit){requireLive();return runScopedImport(scope,schedule,key,read,parse,commit)},readDataURL:readScopedDataURL,modal(title,body,actions=[]){if(root)throw Error('工作台重复挂载');const close=ports.modal(title,body,actions);closeView=close;root=body;scope=scopeFor(body);scope.own?.("view-media",()=>releaseWorkbenchMedia(body,onCleanupFault));return close},
 btn(label,fn,...args){return ports.btn(label,(...a)=>{if(live())return fn(...a)},...args)},
 download(...args){requireLive();return ports.download(...args)},
 u97Named(...args){requireLive();return ports.u97Named(...args)}};
 if(ports.readDraft){baseline=JSON.stringify(ports.readDraft());Object.defineProperty(view,'draft',{get:()=>structuredClone(ports.readDraft()),set(value){requireLive();if(JSON.stringify(ports.readDraft())!==baseline)throw Error('工作台草稿已变化，请重新打开');ports.writeDraft(structuredClone(value));baseline=JSON.stringify(ports.readDraft())}})}
 try{return module.mount(view)}catch(e){if(root){try{closeView?.()}catch(err){try{onCleanupFault('close',err)}catch{}}finally{try{scope?.dispose?.()}catch(err){try{onCleanupFault('scope',err)}catch{}}if(root.isConnected){const cover=root.closest?.('.modalcover,.u53dock');if(cover?.isConnected)cover.remove()}}}throw e}
}
