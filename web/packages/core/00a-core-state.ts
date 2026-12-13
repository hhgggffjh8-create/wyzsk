interface DomainRecord { value: unknown; validate: (value: unknown) => boolean; revision: number }
// RC63: shared session state. Legacy global aliases are compatibility accessors, not separate stores.
function ksCreateStateStore(bus=ksCreateEventBus()){const records=new Map<string, DomainRecord>();let revision=0,validating=false;
 function define(key: string,value: unknown,validate: (value: unknown) => boolean){if(validating||typeof key!=='string'||!key||records.has(key)||typeof validate!=='function')throw Error('Invalid state definition: '+key);validating=true;try{if(!validate(value))throw Error('Invalid state definition: '+key);records.set(key,{value,validate,revision:0})}finally{validating=false}}
 function get(key: string){if(!records.has(key))throw Error('Unknown state: '+key);return records.get(key).value}
 // RC135: plain own-data patches only; no accessor evaluation or reentrant writes during validation.
 function transact(patch: object,expected=revision){if(validating)throw Error('Reentrant state validation');if(expected!==revision)throw Error('Stale state transaction');if(!patch||typeof patch!=='object'||![Object.prototype,null].includes(Object.getPrototypeOf(patch)))throw Error('Invalid state patch');const keys=Reflect.ownKeys(patch),changes: [string,unknown,DomainRecord][]=[];validating=true;try{for(const key of keys){const d=Object.getOwnPropertyDescriptor(patch,key);if(typeof key!=='string'||!d?.enumerable||!Object.hasOwn(d,'value'))throw Error('Invalid state patch field');const rec=records.get(key);if(!rec||!rec.validate(d.value))throw Error('Invalid state: '+key);if(!Object.is(rec.value,d.value))changes.push([key,d.value,rec])}if(!changes.length)return revision;const next=++revision;for(const [key,value,rec] of changes){rec.value=value;rec.revision=next}}finally{validating=false}const next=revision;bus.emit('state.commit',{revision:next,keys:Object.freeze(changes.map(c=>c[0]))});return next}
 function set(key: string,value: unknown){return transact({[key]:value})}
 function subscribe(fn: (event: unknown) => void){return bus.subscribe('state.commit',fn)}
 return Object.freeze({define,get,set,transact,subscribe,revision:()=>revision,diagnostics:()=>({revision,domains:[...records].map(([key,x])=>({key,revision:x.revision})),errors:bus.diagnostics().errors})})}
const ksSessionState=ksCreateStateStore(ksCoreEvents);
function ksStateAlias(name,key,initial,validate){ksSessionState.define(key,initial,validate);Object.defineProperty(window,name,{configurable:false,enumerable:false,get:()=>ksSessionState.get(key),set:value=>ksSessionState.set(key,value)})}

// RC84: project root replacement joins the shared state store. Legacy in-place edits remain supported.
ksStateAlias('state','project',window.state,x=>x?.version===1&&Array.isArray(x.folders)&&Array.isArray(x.resources)&&Array.isArray(x.packages));
