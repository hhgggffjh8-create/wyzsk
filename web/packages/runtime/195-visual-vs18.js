// Workspace surround is a presentation preference, not board background or scene content.
let ksv18Surround='auto';try{const v=localStorage.getItem('studio.visual.surround');if(['auto','paper','graphite'].includes(v))ksv18Surround=v}catch{}
function ksv18Apply(v=ksv18Surround){if(!['auto','paper','graphite'].includes(v))throw Error('无效画布环境');ksv18Surround=v;document.documentElement.dataset.ksv18Surround=v;try{localStorage.setItem('studio.visual.surround',v);return localStorage.getItem('studio.visual.surround')===v}catch{return false}}
ksv18Apply();
const ksv18Settings=u94Settings;u94Settings=function(){const r=ksv18Settings();const root=$('.u94settings');if(!root)return r;const status=el('small',{role:'status',text:'仅影响画布外围，不改变作品背景。'});const ctl=selectInput([['auto','跟随界面'],['paper','纸面灰'],['graphite','石墨灰']],ksv18Surround,v=>{status.textContent=ksv18Apply(v)?'画布环境已保存至本机':'仅当前会话生效（存储不可用）'});root.append(field('独立画布环境',ctl),status);return r};u76Settings=u94Settings;
