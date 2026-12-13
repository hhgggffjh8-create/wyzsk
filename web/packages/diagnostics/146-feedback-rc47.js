// RC47: lifecycle instrumentation of promise-returning shared button factory; no false business success.
const rc47Events=[],rc47Pending=new Map();let rc47Seq=0;function rc47Push(x){rc47Events.push({at:Date.now(),...x});if(rc47Events.length>200)rc47Events.shift()}
function rc47Begin(n){let id=++rc47Seq,owner=n.closest('#overlay .modal'),job={id,owner,context:rc44Context(n),label:rc44Label(n),start:performance.now(),click:rc43Seq};if(rc47Pending.size>=256){rc47Push({id,phase:'未跟踪·容量上限'});return null}rc47Pending.set(id,job);rc47Push({id,phase:'加载',label:job.label,context:job.context,click:job.click});return id}
function rc47End(id,ok){let j=rc47Pending.get(id);if(!j)return;rc47Pending.delete(id);rc47Push({id,phase:j.owner&&!j.owner.isConnected?'所属窗口已退出·结果未验证':ok?'Promise已完成·业务结果未验证':'失败',label:j.label,context:j.context,click:j.click,ms:Math.round(performance.now()-j.start)})}
function rc47Jobs(){return [...rc47Pending.values()].map(j=>({id:j.id,label:j.label,context:j.context,ms:Math.round(performance.now()-j.start),ownerClosed:!!j.owner&&!j.owner.isConnected}))}

// Historical version-only launcher wrapper consolidated in 157-final-reliability.js.
