// RC110: normalize selection before inspector render, explicit selection routes reject dirty drafts.
function ks110Normalize(){if(screen!=='editor'||preview)return;const b=board();if(!b)return;const ids=new Set(b.containers.map(c=>c.id));for(const id of [...multi])if(!ids.has(id))multi.delete(id);if(!ids.has(cid))cid=null;if(selectedRes&&!res(selectedRes))selectedRes=null;if(multi.size>1){cid=null;selectedRes=null}else if(multi.size===1){cid=[...multi][0];selectedRes=null}else if(cid)selectedRes=null;if(g18Active&&!g18Selected())g18Active=null}
function ks110Draft(){return !!(u95Live?.root?.isConnected&&Object.keys(u95Live.draft()).length)}
const ks110Props=renderProps;renderProps=function(){ks110Normalize();return ks110Props()};
const ks110Select=selectC;selectC=function(id){if(!board()?.containers.some(c=>c.id===id))return;if(ks110Draft()){toast('请先应用或放弃常用属性草稿');return}multi.clear();g18Active=null;return ks110Select(id)};
const ks110Switch=switchBoard;switchBoard=function(id){if(!pack()?.boards.some(b=>b.id===id))return;if(ks110Draft()){toast('请先应用或放弃常用属性草稿');return}selectedRes=null;g18Active=null;return ks110Switch(id)};
const ks110Pick=st15Pick;st15Pick=function(c,add=false){if(!board()?.containers.includes(c))return;if(ks110Draft()){toast('请先应用或放弃常用属性草稿');return}return ks110Pick(c,add)};
