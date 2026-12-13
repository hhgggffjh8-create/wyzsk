// RC116: cooperative owner-scoped jobs, integrated with resource import.
const ks116Jobs=new Map();let ks116Seq=0;
function ks116Owner(){return JSON.stringify([screen,pid,bid,folder,ks111NavEpoch,preview])}
function ks116Cancel(id){const j=ks116Jobs.get(id);if(!j)return false;j.controller.abort();return true}
function ks116Sweep(){for(const j of ks116Jobs.values())if(j.owner!==ks116Owner())j.controller.abort()}
async function ks116Run(label,fn,{owner=ks116Owner(),replace=false}={}){if(replace)for(const j of ks116Jobs.values())if(j.label===label)j.controller.abort();const id=++ks116Seq,controller=new AbortController(),j={id,label,owner,controller};ks116Jobs.set(id,j);const assert=()=>{if(controller.signal.aborted||owner!==ks116Owner())throw new DOMException('操作已取消或目标已失效','AbortError')};try{return await ksTasks.run(label,async()=>{assert();const value=await fn({signal:controller.signal,assert});assert();return value},{signal:controller.signal})}finally{ks116Jobs.delete(id)}}
const ks116Go=go,ks116Enter=enterPack,ks116Switch=switchBoard;go=function(...a){try{return ks116Go(...a)}finally{ks116Sweep()}};enterPack=function(...a){try{return ks116Enter(...a)}finally{ks116Sweep()}};switchBoard=function(...a){try{return ks116Switch(...a)}finally{ks116Sweep()}};
const ks116Import=ks111Import;ks111Import=async function(files,t=ks111Target(),read=readFile,seq=++ks111ImportSeq){ks111Assert(t);const list=Array.from(files);return ks116Run('资源导入',async({assert})=>ks116Import(list,t,async f=>{assert();const v=await read(f);assert();return v},seq),{replace:true})};
function ks116Status(){return [...ks116Jobs.values()].map(j=>({id:j.id,label:j.label,owner:j.owner,cancelRequested:j.controller.signal.aborted}))}
function ks116Open(){const root=el('div',{class:'stack'});root.append(el('p',{text:'仅显示已接入的归属任务。取消为协作式：读取等底层工作可能继续至结算，但过期结果不提交。'}));for(const j of ks116Status())root.append(el('div',{class:'row'},el('span',{text:j.label+' #'+j.id}),btn('请求取消',()=>{ks116Cancel(j.id);ks116Open()})));modal('归属任务与取消',root)}
rc21Register('appRC127','归属任务与取消','维护',ks116Open);rc44RouteTitles.appRC127='归属任务与取消';u94Titles.add('归属任务与取消');
