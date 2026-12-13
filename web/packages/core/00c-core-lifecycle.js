// RC65: one shared observer for registered UI resource owners and job scopes.
function ksCreateLifecycle(){const entries=new Map();let observer=null,serial=0;const failures=[];
 function record(e){ksFaults.record("lifecycle",e,{kind:"cleanup"});failures.push(String(e?.message||e).slice(0,300));if(failures.length>64)failures.shift()}
 function scan(){for(const [owner,entry] of [...entries]){try{if(entry.root.isConnected){entry.mounted=true;if(entry.timer){clearTimeout(entry.timer);entry.timer=null}}else if(entry.mounted||performance.now()>=entry.deadline){try{owner.dispose()}finally{untrack(owner)}}}catch(e){record(e)}}if(!entries.size&&observer){observer.disconnect();observer=null}}
 function track(root,owner,kind,{graceMs=0}={}){if(!root||(!root.isConnected&&!(graceMs>0))||typeof owner.dispose!=='function'||entries.has(owner))throw Error('Invalid lifecycle owner');let entry={root,kind,id:++serial,mounted:root.isConnected,deadline:performance.now()+Math.min(1000,Math.max(0,graceMs)),timer:null};entries.set(owner,entry);if(!entry.mounted)entry.timer=setTimeout(scan,Math.min(1000,graceMs)+5);if(!observer){observer=new MutationObserver(scan);observer.observe(document.body,{childList:true,subtree:true})}return ()=>untrack(owner)}
 function untrack(owner){let entry=entries.get(owner);if(entry?.timer)clearTimeout(entry.timer);entries.delete(owner);if(!entries.size&&observer){observer.disconnect();observer=null}}
 return Object.freeze({track,untrack,scan,size:()=>entries.size,diagnostics:()=>({owners:[...entries.values()].map(x=>({id:x.id,kind:x.kind,connected:x.root.isConnected})),observers:observer?1:0,errors:failures.slice()})})}
const ksLifecycle=ksCreateLifecycle();

// RC122: shared resource ledger for existing task scopes and resource owners.
// No global browser API patches. Same-owner duplicate registration is idempotent.
function ks122Resources(live,log=()=>{}){
 const entries=new Map(),bindings=[];let disposed=false;
 function assertOpen(){if(disposed||!live())throw Error('资源所属窗口已释放或脱离');}
 function fault(e,kind){ksFaults.record('scope-resource',e,{kind});}
 function own(kind,release){assertOpen();if(typeof release!=='function')throw TypeError('缺少释放回调');const token=Symbol(kind);entries.set(token,{kind,release});log('acquired',kind);return ()=>{const r=entries.get(token);if(!r)return false;entries.delete(token);try{r.release();log('released',kind)}catch(e){fault(e,'cleanup');log('release-error',kind)}return true;};}
 function invoke(fn,self,args){if(disposed||!live())return;try{const v=fn.apply(self,args);if(v&&typeof v.then==='function')Promise.resolve(v).catch(e=>fault(e,'callback'));}catch(e){fault(e,'callback');}}
 function timer(kind,fn,ms){assertOpen();if(typeof fn!=='function')throw TypeError('无效回调');let id,release;const cb=(...args)=>{if(kind!=='interval')release();invoke(fn,undefined,args)};if(kind==='frame')id=requestAnimationFrame(cb);else if(kind==='interval')id=setInterval(cb,ms);else id=setTimeout(cb,ms);release=own(kind,()=>kind==='frame'?cancelAnimationFrame(id):kind==='interval'?clearInterval(id):clearTimeout(id));return {id,release};}
 function forget(rec){const i=bindings.indexOf(rec);if(i>=0)bindings.splice(i,1);}
 function listen(target,type,fn,opts={}){assertOpen();if(typeof fn!=='function')throw TypeError('无效监听器');const o=typeof opts==='boolean'?{capture:opts}:opts||{},capture=!!o.capture,signal=o.signal;if(signal?.aborted)return ()=>false;const old=bindings.find(r=>r.kind==='listener'&&r.target===target&&r.type===type&&r.fn===fn&&r.capture===capture);if(old)return old.release;const rec={kind:'listener',target,type,fn,capture};const handler=function(...args){if(o.once)rec.release();invoke(fn,this,args)};const abort=()=>rec.release();target.addEventListener(type,handler,{capture,passive:o.passive,once:false});rec.release=own('listener',()=>{forget(rec);target.removeEventListener(type,handler,capture);signal?.removeEventListener('abort',abort)});bindings.push(rec);signal?.addEventListener('abort',abort,{once:true});return rec.release;}
 function subscribe(bus,type,fn){assertOpen();if(typeof fn!=='function')throw TypeError('无效订阅');const old=bindings.find(r=>r.kind==='event-subscription'&&r.target===bus&&r.type===type&&r.fn===fn);if(old)return old.release;const rec={kind:'event-subscription',target:bus,type,fn};const unsubscribe=bus.subscribe(type,e=>invoke(fn,undefined,[e]));rec.release=own(rec.kind,()=>{forget(rec);unsubscribe()});bindings.push(rec);return rec.release;}
 function dispose(){if(disposed)return;disposed=true;for(const [token,r] of entries){entries.delete(token);try{r.release();log('released',r.kind)}catch(e){fault(e,'cleanup');log('release-error',r.kind)}}bindings.length=0;}
 return Object.freeze({own,listen,subscribe,timer,dispose,stats:()=>[...entries.values()].map(x=>x.kind)});
}

// RC132: independent cleanup steps, diagnostics on failure rather than aborting remaining releases.
function ks132Cleanup(kind,fn){try{fn();return true}catch(e){ksFaults.record('resource-cleanup',e,{kind});return false}}
function ks132OwnTransientFrame(frame){const owner={dispose(){ks132Cleanup('iframe-srcdoc',()=>frame.removeAttribute('srcdoc'));ks132Cleanup('iframe-src',()=>frame.removeAttribute('src'));ksLifecycle.untrack(owner)}};ksLifecycle.track(frame,owner,'workspace-transient-frame');return owner}
