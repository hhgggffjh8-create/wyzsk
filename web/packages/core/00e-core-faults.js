// RC67: bounded fault journal and per-entry circuit breaker.
function ksCreateFaultJournal({clock=Date.now,threshold=3,windowMs=30000,capacity=200}={}){
 const rows=[], circuits=new Map();let seq=0;
 function record(source,error,{kind='runtime',owner=null}={}){const at=clock(),row=Object.freeze({id:++seq,at,source:String(source).slice(0,100),kind:String(kind).slice(0,40),errorType:error instanceof TypeError?'TypeError':error instanceof RangeError?'RangeError':error instanceof SyntaxError?'SyntaxError':error?.name==='AbortError'?'AbortError':'Error',owner});rows.push(row);if(rows.length>capacity)rows.shift();if(owner){let c=circuits.get(owner)||{times:[],blocked:false};c.times=c.times.filter(t=>at-t<windowMs);c.times.push(at);if(c.times.length>=threshold)c.blocked=true;circuits.set(owner,c)}return row}
 function guard(owner,fn){if(circuits.get(owner)?.blocked)throw Error('工具已隔离，请在故障中心复核后解除');try{const r=fn();if(r&&typeof r.then==='function')return Promise.resolve(r).catch(e=>{if(e?.name!=='AbortError')record('tool',e,{owner});throw e});return r}catch(e){if(e?.name!=='AbortError')record('tool',e,{owner});throw e}}
 return Object.freeze({record,guard,blocked:owner=>!!circuits.get(owner)?.blocked,reset:(owner,confirmed)=>{if(confirmed!==true)throw Error('解除隔离需要确认');circuits.delete(owner)},snapshot:()=>({total:seq,records:rows.slice(),blocked:[...circuits].filter(([,x])=>x.blocked).map(([id])=>id)})})
}
const ksFaults=ksCreateFaultJournal();
window.addEventListener('error',e=>{if(e instanceof ErrorEvent)ksFaults.record('window',e.error,{kind:'uncaught'});else ksFaults.record('resource',null,{kind:'load'})},true);
window.addEventListener('unhandledrejection',e=>ksFaults.record('window',e.reason,{kind:'unhandled-rejection'}));
