import {runEngine,loaded} from './engines.mjs';
self.onmessage=async({data:m})=>{try{const value=await runEngine(m.key,m.design,m.params);self.postMessage({id:m.id,ok:true,value,loaded:loaded()})}catch(e){self.postMessage({id:m.id,ok:false,error:String(e?.message||e),loaded:loaded()})}};
