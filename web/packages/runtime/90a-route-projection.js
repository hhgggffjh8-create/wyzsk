// RC121: preserve append ordering, task first-wins, and fresh projection rows.
function ks121CreateRoutes(){const records=new Map();return Object.freeze({
 register(id,label,group,run,taskGroup=null,source=null){if(typeof id!=='string'||!id||records.has(id)||typeof label!=='string'||!label||typeof group!=='string'||typeof run!=='function'||(taskGroup!==null&&(typeof taskGroup!=='string'||typeof source!=='string')))throw Error('历史入口注册冲突 '+id);records.set(id,Object.freeze({id,label,group,run,taskGroup,source}));},
 commands(base){return [...base,...[...records.values()].map(r=>[r.id,r.label,r.group,r.run])]},
 items(base){const rows=base.slice(),ids=new Set(rows.map(x=>x.id));for(const r of records.values())if(r.taskGroup!==null&&!ids.has(r.id)){rows.push({id:r.id,label:r.label,group:r.taskGroup,run:r.run,disabled:false,source:r.source});ids.add(r.id)}return rows},
 list(){return [...records.values()].map(({id,label,group,taskGroup,source})=>({id,label,group,taskGroup,source}))}
})}
