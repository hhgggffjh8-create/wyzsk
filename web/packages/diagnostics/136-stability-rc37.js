// RC37: bounded interaction failure records; no global throttling.
const rc37Failures=[];
function rc37Failure(n,error){ksFaults.record("button",error,{kind:"interaction"});rc37Failures.push({at:Date.now(),button:(n.textContent||'').trim().slice(0,80),kind:error?.name||'Error'});if(rc37Failures.length>64)rc37Failures.shift();console.error('Button operation failed',error);if(n.isConnected)toast('操作失败，请检查输入后重试。')}
function rc37Inventory(root=document){return [...root.querySelectorAll('button')].filter(n=>n.isConnected&&n.getClientRects().length).map(n=>({label:(n.getAttribute('aria-label')||n.title||n.textContent||'').trim().slice(0,100),disabled:n.matches(':disabled')||!!n.closest('[inert]'),busy:n.getAttribute('aria-busy')==='true'}))}
function rc37Open(){let q=rc37Inventory(),root=el('div',{class:'stack'},el('p',{text:'当前可见按钮 '+q.length+' 个；错误记录仅保留最近64条，不包含工程内容。'}),el('pre',{text:JSON.stringify(q,null,2)}),el('pre',{text:JSON.stringify(rc37Failures,null,2)}));modal('交互诊断',root)}
rc21Register('appRC37','交互诊断','维护',rc37Open);u94Titles.add('交互诊断');
// Historical version-only launcher wrapper consolidated in 157-final-reliability.js.
