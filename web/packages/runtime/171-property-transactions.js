// RC93: real property inspector operations use the existing project transaction.
function ks93ApplyProperties(ctx,patch){
 const live=u95Context();if(!live||live.obj!==ctx.obj||live.key!==ctx.key||live.kind!==ctx.kind)throw Error('对象已切换');
 const tx=ksProjectTx.begin();const p=tx.draft.packages.find(x=>x.id===pid),b=p?.boards.find(x=>x.id===bid);const target=ctx.kind==='board'?b: b?.containers.find(x=>x.id===cid);
 if(!target||target.id!==ctx.obj.id)throw Error('事务目标已失效');
 // Validate again at the public boundary. A caller cannot inject a reference or a permission field.
 const clean=u95Patch(ctx.kind,u95Snapshot(ctx.kind,ctx.obj),ctx.obj,patch);
 if(!Object.keys(clean).length){tx.abort();return 0}Object.assign(target,clean);return tx.commit();
}
