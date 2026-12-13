// RC62: shared registry for RC3–RC20 legacy command/task projections.
// Keep legacy order and metadata; the later RC21 catalog retains precedence.
function ksCreateLegacyToolRegistry(){const records=new Map();return Object.freeze({register(id,label,run){if(!/^appRC\d+$/.test(id)||typeof label!=='string'||!label.trim()||typeof run!=='function'||records.has(id))throw Error('Invalid or duplicate tool '+id);records.set(id,Object.freeze({id,label,run}));},items(){return [...records.values()].map(x=>({...x,group:'创作与开发',disabled:false,source:'知识应用'}));},commands(){return [...records.values()].map(x=>[x.id,x.label,'创作',x.run]);},list(){return [...records.values()].map(({id,label})=>({id,label}));}})}
const ksLegacyToolRegistry=ksCreateLegacyToolRegistry(),ksLegacyItemsBase=u93Items,ksLegacyCommandsBase=u61Commands;
function ksRegisterLegacyTool(id,label,run){ksLegacyToolRegistry.register(id,label,run)}
u93Items=function(){return [...ksLegacyItemsBase(),...ksLegacyToolRegistry.items()]};
u61Commands=function(){return [...ksLegacyCommandsBase(),...ksLegacyToolRegistry.commands()]};
