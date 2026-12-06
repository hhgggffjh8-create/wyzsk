// Immutable, content-addressed records. The on-disk manifest is not an exchange format.
// JSON domain fields (including unknown extensions) are retained without a whitelist.
const encoder=new TextEncoder(),keyPattern=/^(json|payload):[a-f0-9]{64}$/;
export async function chunkKey(kind,text){if(!['json','payload'].includes(kind)||typeof text!=='string')throw Error('检查点数据无效');const bytes=await crypto.subtle.digest('SHA-256',encoder.encode(kind==='payload'?JSON.stringify(text):text));return kind+':'+Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('')}
function json(value){return JSON.stringify(value,(k,v)=>{if(typeof v==='undefined'||typeof v==='function'||typeof v==='symbol'||typeof v==='bigint'||typeof v==='number'&&!Number.isFinite(v))throw Error('检查点包含非 JSON 数据：'+k);return v})}
function list(x){if(!Array.isArray(x))throw Error('检查点清单数组无效');return x}
export function checkpointKeys(m){if(!m||m.format!==2||!Number.isSafeInteger(m.revision)||m.revision<0)throw Error('检查点版本无效');const keys=[m.root,m.data];for(const p of list(m.packages)){keys.push(p.key);for(const b of list(p.boards)){keys.push(b.key,...list(b.containers))}}for(const r of list(m.resources))keys.push(r.key,r.payload);if(keys.some(k=>typeof k!=='string'||!keyPattern.test(k)))throw Error('检查点引用无效');return [...new Set(keys)]}
export async function encodeCheckpoint(record,prior=new Map()){
 const chunks=new Map(),memo=new Map();
 async function add(kind,text,resourceId){let key;const old=resourceId===undefined?null:prior.get(resourceId);if(old?.text===text)key=old.key;else key=await chunkKey(kind,text);if(resourceId!==undefined)memo.set(resourceId,{text,key});if(!chunks.has(key))chunks.set(key,text);return key}
 const obj=async v=>add('json',json(v)),{data,...root}=record,{packages,resources,...header}=data;
 const manifest={format:2,revision:record.revision,root:await obj(root),data:await obj(header),packages:[],resources:[]};
 for(const {boards,...p} of packages){const out={key:await obj(p),boards:[]};for(const {containers,...b} of boards){const row={key:await obj(b),containers:[]};for(const c of containers)row.containers.push(await obj(c));out.boards.push(row)}manifest.packages.push(out)}
 for(const {data,...r} of resources){if(typeof data!=='string')throw Error('资源内容无效');manifest.resources.push({key:await obj(r),payload:await add('payload',data,r.id)})}
 checkpointKeys(manifest);return {manifest,chunks,memo};
}
export async function decodeCheckpoint(manifest,chunks){const keys=checkpointKeys(manifest),decoded=new Map();for(const key of keys){const raw=chunks.get(key);if(raw===undefined)throw Error('检查点缺少数据：'+key);const text=typeof raw==='string'?raw:raw instanceof Blob&&key.startsWith('payload:')?JSON.parse(await raw.text()):null;if(text===null||await chunkKey(key.split(':')[0],text)!==key)throw Error('检查点校验失败：'+key);decoded.set(key,key.startsWith('json:')?JSON.parse(text):text)}
 const get=(key,type)=>{if(!key.startsWith(type+':'))throw Error('检查点数据类型错误');return decoded.get(key)};
 const root=get(manifest.root,'json'),data=get(manifest.data,'json');if(root.revision!==manifest.revision)throw Error('检查点修订号不一致');
 data.packages=manifest.packages.map(p=>({...get(p.key,'json'),boards:p.boards.map(b=>({...get(b.key,'json'),containers:b.containers.map(c=>get(c,'json'))}))}));data.resources=manifest.resources.map(r=>({...get(r.key,'json'),data:get(r.payload,'payload')}));return {...root,data};
}
