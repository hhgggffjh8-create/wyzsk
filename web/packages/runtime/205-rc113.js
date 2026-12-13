// RC113: read-only legacy/professional integration coverage (registered routes, not inferred runtime success).
function ks113Coverage(){const legacy=ksLegacyToolRegistry.list(),commands=u61Commands(),items=u93Items();return legacy.map(r=>({id:r.id,label:r.label,commandCount:commands.filter(x=>x[0]===r.id).length,taskCount:items.filter(x=>x.id===r.id).length}))}
function ks113Open(){const root=el('div',{class:'stack'});root.append(el('p',{text:'旧工具登记、命令及任务投影检查。数量只说明登记状态，不代表全部专业业务已迁移。'}),el('pre',{style:'max-height:60vh;overflow:auto',text:JSON.stringify(ks113Coverage(),null,2)}));modal('旧模块与专业工具登记检查',root)}
rc21Register('appRC124','旧模块与专业工具登记检查','维护',ks113Open);rc44RouteTitles.appRC124='旧模块与专业工具登记检查';u94Titles.add('旧模块与专业工具登记检查');
