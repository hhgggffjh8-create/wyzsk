// V0.90: module entry lifecycle, dependency validation and isolated metadata events.
// The legacy implementation remains authoritative. Entry visibility is NOT runtime unloading.
function u90CreateRegistry(gate=()=>{},bus=ksCreateEventBus()){
 const records=new Map(),events=[];
 function emit(type,detail={}){const event=bus.emit(type,{module:String(detail.module||''),status:String(detail.status||'')});events.push(event);if(events.length>80)events.shift();return event}
 function subscribe(type,fn){if(typeof fn!=='function')throw Error('监听器必须是函数');return type==='*'?bus.subscribe('*',e=>{if(e.type.startsWith('module.'))return fn(e)}):bus.subscribe(type,fn)}
 function register(def){if(!def||!/^[-a-z0-9.]{1,48}$/.test(def.id)||records.has(def.id)||!Array.isArray(def.deps)||new Set(def.deps).size!==def.deps.length||typeof def.open!=='function')throw Error('模块定义错误或 ID 重复');records.set(def.id,{def:Object.freeze({...def,deps:Object.freeze([...def.deps])}),active:false,visible:true});return def.id}
 function order(ids=[...records.keys()]){const temp=new Set(),done=new Set(),result=[];function visit(id){if(done.has(id))return;if(temp.has(id))throw Error('模块循环依赖：'+id);const r=records.get(id);if(!r)throw Error('缺少依赖：'+id);temp.add(id);for(const d of r.def.deps)visit(d);temp.delete(id);done.add(id);result.push(id)}for(const id of ids)visit(id);return result}
 function activate(id){for(const key of order([id])){const r=records.get(key);if(!r.active){r.active=true;emit('module.activate',{module:key,status:'active'})}}}
 function open(id){const r=records.get(id);if(!r)throw Error('未知模块');if(!r.visible)throw Error('入口已隐藏，请先恢复');gate(id);try{activate(id);const v=r.def.open();if(v&&typeof v.then==='function')return v.then(x=>{emit('module.open',{module:id,status:'ok'});return x},e=>{emit('module.error',{module:id,status:'failed'});throw e});emit('module.open',{module:id,status:'ok'});return v}catch(e){emit('module.error',{module:id,status:'failed'});throw e}}
 function visibility(id,value){const r=records.get(id);if(!r)throw Error('未知模块');r.visible=!!value;emit('module.visibility',{module:id,status:r.visible?'visible':'hidden'})}
 function list(){return [...records.values()].map(r=>({id:r.def.id,title:r.def.title,group:r.def.group,description:r.def.description,version:r.def.version,deps:[...r.def.deps],active:r.active,visible:r.visible}))}
 return Object.freeze({register,order,activate,open,visibility,list,subscribe,emit,history:()=>events.slice()})
}
const u90Registry=u90CreateRegistry(id=>u91Control.guard(id),ksCoreEvents);
