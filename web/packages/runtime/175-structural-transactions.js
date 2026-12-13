// RC99: common transaction entry for structural edits. Only validated draft is installed.
function ks99Edit(label,mutate){
 if(preview||screen!=='editor')throw Error('仅允许在编辑模式修改工程');ks92CheckpointGate.assertIdle();
 if(u95Live?.root?.isConnected&&Object.keys(u95Live.draft()).length)throw Error('请先应用或放弃常用属性草稿');
 const tx=ksProjectTx.begin(),p=tx.draft.packages.find(x=>x.id===pid),b=p?.boards.find(x=>x.id===bid);if(!p||!b){tx.abort();throw Error('编辑目标已失效')}
 try{let result=mutate(p,b);if(result===undefined){tx.abort();return null}u97Named(label,'结构编辑',()=>tx.commit());return result}catch(e){tx.abort();throw e}
}
function ks99AddBoard(){return ks99Edit('新建画板',p=>{const b=makeBoard('画板 '+(p.boards.length+1));p.boards.push(b);return b.id})}
function ks99AddContainer(type){if(!Object.hasOwn(types,type))throw Error('未知容器类型');return ks99Edit('新建容器',(p,b)=>{const n=b.containers.length,c=makeC(type,types[type]+'容器 '+(n+1),{x:40+n*12%180,y:45+n*14%140});b.containers.push(c);return c.id})}
function ks99Reorder(delta){if(delta!==1&&delta!==-1)throw Error('非法排序方向');return ks99Edit('画板排序',(p,b)=>{const i=p.boards.findIndex(x=>x.id===b.id),j=i+delta;if(j<0||j>=p.boards.length)return;[p.boards[i],p.boards[j]]=[p.boards[j],p.boards[i]];return b.id})}

