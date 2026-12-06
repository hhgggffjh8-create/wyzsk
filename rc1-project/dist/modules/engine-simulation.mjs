export function rc7Engine(parserFactory,eventFactory){
 const formula=parserFactory(),events=eventFactory(formula),fail=m=>{throw Error(m)},finite=(n)=>Number.isFinite(n)&&Math.abs(n)<=1e9;
 function compile(raw){if(raw?.format!=='wk-sim-v1')fail('仿真格式无效');const ec=events.compile(raw.event),d=ec.design;
 const graph=formula.validate({format:'wk-graph-v1',title:d.title,layout:'grid',inputs:d.vars.map(v=>({id:v.id,label:v.label,min:v.min,max:v.max,step:0.01,value:v.initial,control:'number'})),nodes:raw.nodes});const names=new Set([...d.vars.map(v=>v.id),...graph.design.nodes.map(n=>n.id)]);
 const scene=raw.scene;if(!scene||!names.has(scene.x)||!names.has(scene.y)||!names.has(scene.clock)||!names.has(scene.sample)||!Array.isArray(scene.frames)||scene.frames.length<2||scene.frames.length>32)fail('场景绑定或关键帧无效');const frames=scene.frames.map(f=>{if(!finite(f.t)||!finite(f.r)||f.r<2||f.r>40)fail('关键帧时间或半径无效');return {t:f.t,r:f.r}});if(frames.some((f,i)=>i&&f.t<=frames[i-1].t))fail('关键帧必须按时间严格递增');const bounds=scene.bounds;if(!Array.isArray(bounds)||bounds.length!==4||!bounds.every(finite)||bounds[1]<=bounds[0]||bounds[3]<=bounds[2])fail('场景坐标范围无效');const design={format:'wk-sim-v1',event:d,nodes:graph.design.nodes,scene:{x:scene.x,y:scene.y,clock:scene.clock,sample:scene.sample,frames,bounds}};const c={design,ec,graph};derive(c,events.initial(ec));return c}
 function interp(frames,t){if(t<=frames[0].t)return frames[0].r;for(let i=1;i<frames.length;i++)if(t<=frames[i].t){const a=frames[i-1],b=frames[i];return a.r+(b.r-a.r)*(t-a.t)/(b.t-a.t)}return frames.at(-1).r}
 function derive(c,s){const q=formula.run(c.graph,s.values);if(q.error)fail(q.error);const v=q.env,b=c.design.scene;return {env:v,trace:q.trace,object:{x:v[b.x],y:v[b.y],r:interp(b.frames,v[b.clock])},sample:v[b.sample]}}
 function initial(c){return events.initial(c.ec)}
 function restore(c,s){const q=events.restore(c.ec,s);derive(c,q);return q}
 function dispatch(c,s,id,v=0){const q=events.dispatch(c.ec,s,id,v);try{return {...q,derived:derive(c,q.state)}}catch(e){return {state:s,status:'error',trace:[...q.trace,'派生计算失败，事件回滚：'+e.message],derived:derive(c,s)}}}
 return {compile,derive,initial,restore,dispatch,interp};
}
