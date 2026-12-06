// M17/M18: original behavior, explicit dependencies provided by the compatibility adapter.
export function ks99Edit(ports,label,mutate){const {screen,preview,ks92CheckpointGate,u95Live,ksProjectTx,pid,bid,u97Named}=ports;
 if(preview||screen!=='editor')throw Error('仅允许在编辑模式修改工程');ks92CheckpointGate.assertIdle();
 if(u95Live?.root?.isConnected&&Object.keys(u95Live.draft()).length)throw Error('请先应用或放弃常用属性草稿');
 const tx=ksProjectTx.begin(),p=tx.draft.packages.find(x=>x.id===pid),b=p?.boards.find(x=>x.id===bid);if(!p||!b){tx.abort();throw Error('编辑目标已失效')}
 try{let result=mutate(p,b);if(result===undefined){tx.abort();return null}u97Named(label,'结构编辑',()=>tx.commit());return result}catch(e){tx.abort();throw e}
}
export function ks99AddBoard(ports){const {ks99Edit,makeBoard}=ports;return ks99Edit('新建画板',p=>{const b=makeBoard('画板 '+(p.boards.length+1));p.boards.push(b);return b.id})}
export function ks99AddContainer(ports,type){const {ks99Edit,makeC,types}=ports;if(!Object.hasOwn(types,type))throw Error('未知容器类型');return ks99Edit('新建容器',(p,b)=>{const n=b.containers.length,c=makeC(type,types[type]+'容器 '+(n+1),{x:40+n*12%180,y:45+n*14%140});b.containers.push(c);return c.id})}
export function ks99Reorder(ports,delta){const {ks99Edit}=ports;if(delta!==1&&delta!==-1)throw Error('非法排序方向');return ks99Edit('画板排序',(p,b)=>{const i=p.boards.findIndex(x=>x.id===b.id),j=i+delta;if(j<0||j>=p.boards.length)return;[p.boards[i],p.boards[j]]=[p.boards[j],p.boards[i]];return b.id})}
export function ks129Write(ports,label,mutate){const {preview,ks92CheckpointGate,ks110Draft,ux11Inline,ux11Drag,ux12Gesture,ksProjectTx,u97Named}=ports;
 if(preview)throw Error('预览模式不可修改工程');
 ks92CheckpointGate.assertIdle();if(ks110Draft()||ux11Inline||ux11Drag||ux12Gesture)throw Error('请先结束当前编辑或处理属性草稿');
 const tx=ksProjectTx.begin();try{const result=mutate(tx.draft);if(result===undefined){tx.abort();return null}u97Named(label,'结构编辑',()=>tx.commit());return result}catch(e){tx.abort();throw e}
}
export function ks129Rename(ports,t,value){const {ks129Owner,ks129Name,ks129Write,ks129RenameTarget}=ports;ks129Owner(t.owner);const name=ks129Name(value),key=t.kind==='package'?'title':'name';return ks129Write('重命名'+({package:'知识包',board:'画板',container:'容器',group:'编组'}[t.kind]||'对象'),s=>{const obj=ks129RenameTarget(s,t);if(!obj||obj.id!==t.id||obj[key]!==t.base)throw Error('目标已失效或名称已更新');if(obj.fixed)throw Error('请先解锁对象');if(obj[key]===name)return;obj[key]=name;return obj.id})}
export function ks129ResourceEdit(ports,id,patch,expected,owner){const {ks129Owner,ks129Write,ks129ResourceBase,u66Name}=ports;if(owner!==undefined)ks129Owner(owner);return ks129Write('资源元数据编辑',s=>{const r=s.resources.find(x=>x.id===id);if(!r||expected!==undefined&&ks129ResourceBase(r)!==expected)throw Error('资源已失效或元数据已更新');const name=u66Name(patch.name??r.name),dest=patch.folder??r.folder??'';if(dest&&!s.folders.includes(dest))throw Error('文件夹不存在');const tags=patch.tags===undefined?undefined:[...new Set(patch.tags.map(t=>String(t).trim()).filter(Boolean))];if(tags&&(tags.length>15||tags.some(t=>t.length>32)))throw Error('最多15个标签，每个32字符');if(name===r.name&&dest===(r.folder??'')&&(tags===undefined||JSON.stringify(tags)===JSON.stringify(r.tags66??[])))return;Object.assign(r,{name,folder:dest});if(tags!==undefined)r.tags66=tags;return id})}
