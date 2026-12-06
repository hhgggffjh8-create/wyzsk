// Synchronous legacy engine API with lazy service instances; JS module definitions stay resident.
export function createEngineLifetimes(host,aliases,{canRelease=()=>true,onFault=()=>{}}={}){
 const entries=Object.entries(aliases);let queued=false,releases=0,releasing=false;
 const fault=(id,e)=>{try{onFault(id,e)}catch{}};
 function install(target){for(const [name] of entries)if(Object.hasOwn(target,name))throw Error('Engine alias collision: '+name);for(const [name,id] of entries)Object.defineProperty(target,name,{configurable:false,enumerable:false,get:()=>host.resolve(id)})}
 function releaseIdle(){if(releasing)return 0;let count=0;releasing=true;try{if(!canRelease())return 0;for(const id of host.validate().reverse()){if(!canRelease())break;try{if(host.release(id)){count++;releases++}}catch(e){fault(id,e)}}}catch(e){fault('idle-release',e)}finally{releasing=false}return count}
 function schedule(){if(queued)return;queued=true;queueMicrotask(()=>{queued=false;releaseIdle()})}
 return Object.freeze({install,releaseIdle,schedule,inspect:()=>({services:host.inspect(),queued,releases,releasing})})
}
