// M16: explicit synchronous service dependencies; legacy-owned singleton services are pinned.
export function createSubsystemHost({onEvent=()=>{},onFault=()=>{}}={}){
 const records=new Map(),stack=[];
 const notify=(kind,id)=>{try{onEvent({kind,id})}catch(e){try{onFault(id,e)}catch{}}};
 function define({id,deps=[],create,dispose,pinned=false}){
  if(typeof id!=='string'||!/^[-a-z0-9.]{1,48}$/.test(id)||records.has(id)||!Array.isArray(deps)||new Set(deps).size!==deps.length||deps.some(x=>typeof x!=='string')||typeof create!=='function'||(dispose!==undefined&&typeof dispose!=='function'))throw Error('Invalid subsystem definition: '+id);
  records.set(id,{id,deps:[...deps],create,dispose,pinned,status:'idle',value:undefined,attempts:0});return id;
 }
 function record(id){const r=records.get(id);if(!r)throw Error('Unknown subsystem: '+id);return r}
 function validate(ids=[...records.keys()]){const seen=new Set(),active=new Set(),order=[];function walk(id){if(active.has(id))throw Error('Circular subsystem dependency: '+id);if(seen.has(id))return;const r=record(id);active.add(id);r.deps.forEach(walk);active.delete(id);seen.add(id);order.push(id)}ids.forEach(walk);return order}
 function resolve(id){validate([id]);return load(id)}
 function load(id){const r=record(id);if(r.status==='ready')return r.value;if(r.status==='starting')throw Error('Reentrant subsystem: '+[...stack,id].join(' -> '));r.status='starting';r.attempts++;stack.push(id);try{const deps=Object.freeze(Object.fromEntries(r.deps.map(d=>[d,load(d)])));const value=r.create(deps);if(value===undefined||value&&typeof value.then==='function')throw Error('Subsystem must return a synchronous service');r.value=value;r.status='ready';notify('ready',id);return value}catch(e){r.status='failed';r.value=undefined;try{onFault(id,e)}catch{}notify('failed',id);throw e}finally{stack.pop()}}
 function release(id){const r=record(id);if(r.pinned)throw Error('Pinned compatibility subsystem: '+id);if(r.status==='starting')throw Error('Subsystem is starting');if([...records.values()].some(x=>x.status==='ready'&&x.deps.includes(id)))throw Error('Subsystem has active dependents: '+id);if(r.status!=='ready')return false;try{r.dispose?.(r.value)}catch(e){try{onFault(id,e)}catch{}throw e}r.value=undefined;r.status='idle';notify('released',id);return true}
 const inspect=()=>[...records.values()].map(({id,deps,status,pinned,attempts})=>({id,deps:[...deps],status,pinned,attempts}));
 return Object.freeze({define,validate,resolve,release,inspect});
}
