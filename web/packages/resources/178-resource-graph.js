// RC103: explicit resource dependency graph, separate from opaque or heuristic references.
function ks103Graph(s=state){const ids=new Set((s.resources||[]).map(r=>r.id)),edges=[],missing=[],opaque=[];const add=(owner,kind,id,field)=>{if(typeof id!=='string'||!id)return;const e={owner,kind,target:id,field};edges.push(e);if(!ids.has(id))missing.push(e)};
 const scanContainer=(owner,c)=>{if(!c||typeof c!=='object')return;for(const id of c.resources||[])add(owner,'container',id,'resources');add(owner,'container',c.componentResourceId,'componentResourceId');for(const a of c.anchors||[]){for(const id of Object.keys(a.imageRects||{}))add(owner,'anchor',id,'imageRects');for(const x of [a,...(a.steps||[]),...(a.otherwise||[])])add(owner,'anchor',x.resourceId,'resourceId')}};
 for(const p of s.packages||[]){for(const id of p.resourceIds||[])add(p.id,'package',id,'resourceIds');for(const b of p.boards||[])for(const c of b.containers||[])scanContainer(c.id,c);for(const m of p.studioMasters||[])scanContainer(m.id,m.shared);for(const t of p.studioTemplates||[])for(const c of t.board?.containers||[])scanContainer(t.id,c)}
 for(const r of s.resources||[]){add(r.id,'resource',r.sourceVideo,'sourceVideo');add(r.id,'resource',r.imageEdit?.originalId,'imageEdit.originalId');if(r.kind==='component'||/html|javascript/i.test(r.mime||''))opaque.push(r.id)}
 return {edges,missing,opaque,scope:'明确字段；动态HTML、运行时字符串及未登记专业扩展不保证完整'};
}
function ks103ResourceHits(id){return ks103Graph().edges.filter(e=>e.target===id).map(e=>'资源依赖 / '+e.kind+' / '+e.owner+' / '+e.field)}
function ks103Open(){const root=el('div',{class:'stack'});root.append(el('p',{text:'只报告已知明确引用边和失效目标。动态引用不自动清理。'}),el('pre',{style:'max-height:60vh;overflow:auto;white-space:pre-wrap',text:JSON.stringify(ks103Graph(),null,2)}));modal('资源依赖图与引用检查',root)}
rc21Register('appRC103','资源依赖图与引用检查','维护',ks103Open);rc44RouteTitles.appRC103='资源依赖图与引用检查';u94Titles.add('资源依赖图与引用检查');

