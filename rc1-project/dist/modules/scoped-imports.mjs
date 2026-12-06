// Local file reads are scoped immediately; parsing is scheduled cooperatively; only latest live job commits.
export async function runScopedImport(scope,schedule,key,read,parse,commit){
 const job=scope.job(key);try{
  const raw=await read(job.signal);if(!job.live())return false;
  const parsed=await schedule('workbench-import',signal=>{if(signal.aborted||!job.live())throw new DOMException('Cancelled','AbortError');return parse(raw)},{signal:job.signal});
  if(!job.live())return false;commit(parsed);return true
 }catch(e){if(!job.live())return false;throw e}finally{job.finish()}
}
export function readScopedDataURL(file,signal){return new Promise((resolve,reject)=>{const reader=new FileReader(),abort=()=>{try{reader.abort()}catch{}finish(false,new DOMException('Cancelled','AbortError'))};let done=false;function finish(ok,value){if(done)return;done=true;signal.removeEventListener('abort',abort);reader.onload=reader.onerror=reader.onabort=null;ok?resolve(value):reject(value)}if(signal.aborted){finish(false,new DOMException('Cancelled','AbortError'));return}signal.addEventListener('abort',abort,{once:true});reader.onload=()=>finish(true,reader.result);reader.onerror=()=>finish(false,reader.error||Error('无法读取文件'));reader.onabort=()=>finish(false,new DOMException('Cancelled','AbortError'));try{reader.readAsDataURL(file)}catch(e){finish(false,e)}})}
