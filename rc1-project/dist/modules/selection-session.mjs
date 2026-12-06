// Selection ownership. Legacy aliases remain writable for old code, but navigation commits atomically.
export function createSelectionSession(initial={}){
 const keys=['pid','bid','cid','folder','selectedRes'];let value={pid:null,bid:null,cid:null,folder:'',selectedRes:null},revision=0;
 function candidate(patch){if(!patch||typeof patch!=='object'||![Object.prototype,null].includes(Object.getPrototypeOf(patch)))throw TypeError('Invalid selection patch');const next={...value};for(const key of Reflect.ownKeys(patch)){const d=Object.getOwnPropertyDescriptor(patch,key);if(typeof key!=='string'||!keys.includes(key)||!d?.enumerable||!Object.hasOwn(d,'value'))throw Error('Invalid selection field: '+String(key));const v=d.value;if(key==='folder'?typeof v!=='string':v!=null&&typeof v!=='string')throw TypeError('Invalid selection: '+key);next[key]=v??null}return next}
 value=candidate(initial);
 function update(patch,expected=revision){if(expected!==revision)throw Error('Stale selection transaction');const next=candidate(patch);if(keys.some(k=>!Object.is(next[k],value[k]))){value=next;revision++}return revision}
 function install(target){for(const k of keys){if(Object.hasOwn(target,k))throw Error('Selection alias collision: '+k)}if(!Object.isExtensible(target))throw Error('Selection alias target is not extensible');for(const k of keys)Object.defineProperty(target,k,{enumerable:false,configurable:false,get:()=>value[k],set:v=>update({[k]:v})})}
 return Object.freeze({install,update,snapshot:()=>Object.freeze({...value,revision}),selectPack:(pid,bid)=>update({pid,bid,cid:null,folder:'',selectedRes:null}),selectBoard:bid=>update({bid,cid:null}),selectContainer:cid=>update({cid,selectedRes:null})})
}
