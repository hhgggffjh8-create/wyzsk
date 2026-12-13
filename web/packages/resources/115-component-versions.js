// RC16: versioned global component snapshots on the existing k31 registry.
function rc16Snapshot(doc,family,version){if(!/^[a-z][a-z0-9.-]{1,60}$/.test(family)||!/^\d{1,4}\.\d{1,4}\.\d{1,4}$/.test(version))throw Error('组件族 ID 或版本格式无效');let adapter=rc15Registry[doc.kind];if(!adapter)throw Error('未知应用类型');let design=adapter.validate(doc.design),model=adapter.model(design),r=model.rs.find(r=>r.kind==='component');if(!r)throw Error('没有 HTML 组件');let html=v6DecodeHtmlData(r.data),manifest=k31Check({...r.componentManifest,id:'wk.release.'+family,title:doc.title,version,category:adapter.group},html);return {format:'wk-release-v1',name:doc.title+'.html',manifest,html,source:{kind:doc.kind,design}}}
function rc16Validate(q){if(q?.format!=='wk-release-v1'||typeof q.name!=='string'||q.name.length>150||!q.manifest?.id?.startsWith('wk.release.')||!/^\d{1,4}\.\d{1,4}\.\d{1,4}$/.test(q.manifest.version))throw Error('版本组件包无效');let manifest=k31Check(q.manifest,q.html);if(!/^wk\.release\.[a-z][a-z0-9.-]{1,60}$/.test(manifest.id))throw Error('组件族无效');let source=null;if(q.source){if(!Object.hasOwn(rc15Registry,q.source.kind))throw Error('未知源应用');source={kind:q.source.kind,design:rc15Registry[q.source.kind].validate(q.source.design)};if(JSON.stringify(source).length>2000000)throw Error('源配置过大')}return {format:q.format,name:q.name,manifest,html:q.html,source}}
function rc16Publish(q){q=rc16Validate(q);return k31Register(q.name,q.html,q.manifest)}
function rc16Catalog(){return k31List().filter(r=>r.componentManifest?.id?.startsWith('wk.release.'))}
function rc16Compatibility(a,b){const changes=[];for(let key of ['inputs','outputs','methods','events']){let next=new Map((b[key]||[]).map(x=>[x.name,x]));for(let p of a[key]||[]){let q=next.get(p.name);if(!q)changes.push({port:key+'.'+p.name,kind:'removed',breaking:true});else if((key==='inputs'||key==='outputs')&&q.type!==p.type)changes.push({port:key+'.'+p.name,kind:'type',breaking:true});next.delete(p.name)}for(let p of next.values())changes.push({port:key+'.'+p.name,kind:'added',breaking:false})}return {breaking:changes.some(x=>x.breaking),changes}}
// Inspect only explicit wires on the reference resource. A component being
// present on a board is not enough: the endpoint and port must both match.
function rc16LinkReview(base, usage, changes) {
  const ports = new Map();
  for (const change of changes) {
    if (change.breaking && /^(inputs|outputs)\./.test(change.port)) {
      ports.set(change.port, change.kind === 'removed' ? '删除' : '类型变化');
    }
  }
  if (!ports.size || !usage.length) return null;

  const body = el('div', {class: 'stack'});
  const review = el('details', {},
    el('summary', {text: '复查对照版本的接口连线', style: {cursor: 'pointer', padding: '10px 0'}}),
    el('small', {text: '只列出使用变更输入或输出的明确连线，不代表运行故障。未检查脚本、方法、事件或未接线的参数。'}),
    body);
  review.addEventListener('toggle', () => {
    if (!review.isConnected || !review.open || body.childElementCount) return;
    let unresolved = 0;
    for (const {p} of usage) {
      if (!Array.isArray(p.componentLinks) || !p.componentLinks.length) continue;
      // Instance IDs are scoped to a package. Do not guess ambiguous endpoints.
      const byId = new Map();
      for (const [i, board] of p.boards.entries()) {
        for (const c of board.containers) {
          if (!c.id) continue;
          byId.set(c.id, byId.has(c.id) ? null : {
            resource: c.componentResourceId, page: i + 1, board: board.name, name: c.name
          });
        }
      }
      const rows = [];
      for (const link of p.componentLinks) {
        const from = byId.get(link?.from), to = byId.get(link?.to);
        if (!from || !to || typeof link.output !== 'string' || typeof link.input !== 'string') {
          unresolved++;
          continue;
        }
        const out = from.resource === base.id && ports.get('outputs.' + link.output);
        const input = to.resource === base.id && ports.get('inputs.' + link.input);
        if (!out && !input) continue;
        rows.push({from, to, link, out, input});
      }
      if (!rows.length) continue;
      const list = el('ol', {style: {paddingInlineStart: '1.5em'}});
      const more = btn('继续显示连线', appendRows);
      function endpoint(node, port, reason) {
        return '第 ' + node.page + ' 张 ' + (node.board || '未命名画板') + ' / ' +
          (node.name || '未命名组件') + ' · ' + port + (reason ? '（' + reason + '）' : '');
      }
      function appendRows() {
        const offset = list.childElementCount;
        for (const {from, to, link, out, input} of rows.slice(offset, offset + 30)) {
          list.append(el('li', {text: endpoint(from, '输出 ' + link.output, out) +
            ' → ' + endpoint(to, '输入 ' + link.input, input)}));
        }
        if (list.childElementCount === rows.length) more.remove();
      }
      body.append(el('section', {}, el('h4', {text: p.title + ' · ' + rows.length + ' 条连线'}),
        el('small', {text: '知识包 ID：' + p.id}), list, more));
      appendRows();
    }
    if (!body.childElementCount) body.append(el('p', {text: '未匹配到使用这些变更端口的明确连线。'}));
    if (unresolved) body.append(el('small', {text: '这些知识包中另有 ' + unresolved + ' 条连线无法确认端点，未计入。'}));
  });
  return review;
}

// Compare the selected reference to the current resource. Never infer which
// version is newer: an author may be considering a rollback or an imported copy.
function rc16ComparePanel(current, candidates) {
  const target = current.componentManifest;
  const direction = el('strong');
  const status = el('p', {role: 'status', 'aria-atomic': 'true'});
  const output = el('div', {class: 'stack'});
  const select = selectInput(candidates.map(r => [r.id, r.componentManifest.version + ' · ' + r.id]),
    candidates[0].id, reset);
  select.setAttribute('aria-label', '对照版本');
  const reference = () => candidates.find(r => r.id === select.value);

  function reset() {
    output.replaceChildren();
    const base = reference();
    direction.textContent = base ?
      '对照版本 ' + base.componentManifest.version + ' → 当前版本 ' + target.version : '';
    status.textContent = base ? '选择对照版本后，点「检查接口变化」。' : '请选择有效的对照版本。';
  }

  function describe(change, source) {
    // A port name can itself contain periods. Only the first separates the group.
    const split = change.port.indexOf('.');
    const group = change.port.slice(0, split);
    const name = change.port.slice(split + 1);
    const labels = {inputs: '输入', outputs: '输出', methods: '方法', events: '事件'};
    const label = labels[group] + ' · ' + name;
    if (change.kind !== 'type') return label;
    const type = m => m[group]?.find(port => port.name === name)?.type ?? '未声明';
    return label + '：' + type(source) + ' → ' + type(target);
  }

  function show() {
    reset();
    const base = reference();
    if (!base) return;
    const source = base.componentManifest;
    const result = rc16Compatibility(source, target);
    status.textContent = !result.changes.length ? '未发现接口名称或输入输出类型变化。' :
      result.breaking ? '存在删除或类型变化，请先复查使用对照版本的画板。' : '只发现新增接口。';
    for (const [kind, title] of [['removed', '删除'], ['type', '类型变化'], ['added', '新增']]) {
      const rows = result.changes.filter(change => change.kind === kind);
      if (!rows.length) continue;
      output.append(el('section', {}, el('h4', {text: title + ' · ' + rows.length + ' 项'}),
        el('ul', {}, rows.map(change => el('li', {text: describe(change, source)})))));
    }
    const usage = k31Usage(base);
    const links = rc16LinkReview(base, usage, result.changes);
    if (links) output.append(links);
    const boardCount = usage.reduce((sum, entry) => sum + entry.boards.length, 0);
    output.append(el('details', {},
      el('summary', {
        text: '对照版本 ' + source.version + ' 的引用 · ' + usage.length + ' 个知识包 · ' + boardCount + ' 张画板',
        style: {cursor: 'pointer', minHeight: '44px', padding: '10px 0'}
      }),
      el('small', {text: '对照资源 ID：' + base.id + '。直接引用不等于连线受影响。'}),
      k31UsagePanel(usage, '对照版本')));
    output.append(el('details', {},
      el('summary', {text: '原始比较结果（JSON）', style: {cursor: 'pointer', padding: '10px 0'}}),
      el('pre', {class: 'rc16pre', text: JSON.stringify(result, null, 2)})));
  }

  reset();
  return el('section', {class: 'stack', 'aria-label': '接口版本比较'},
    el('h3', {text: '比较组件接口'}), field('对照版本', select), direction,
    el('small', {text: '当前资源 ID：' + current.id}),
    el('small', {text: '只比较声明，不判断实际运行是否兼容，不会替换已有组件。'}),
    btn('检查接口变化', show), status, output);
}

function rc16Compose(title,instances){if(!Array.isArray(instances)||!instances.length||instances.length>16)throw Error('实例数量无效');let p=makePack(title),b=makeBoard('组件组合'),rs=[],seen=new Set();b.width=1040;b.height=Math.max(800,Math.ceil(instances.length/2)*330+50);for(let [i,x] of instances.entries()){let r=x.resource;if(!r||r.kind!=='component')throw Error('资源无效');let m=k31Check(r.componentManifest,v6DecodeHtmlData(r.data)),inputs={...v6ManifestDefaults(m),...(x.inputs||{})};if(Object.keys(inputs).some(k=>!m.inputs.some(p=>p.name===k))||m.inputs.some(p=>!v8Type(p.type,inputs[p.name])))throw Error('实例参数无效');if(!seen.has(r.id)){seen.add(r.id);rs.push(structuredClone(r))}b.containers.push(makeC('html',m.title+' · '+(i+1),{x:20+(i%2)*510,y:20+Math.floor(i/2)*330,w:490,h:310,componentResourceId:r.id,resources:[r.id],componentInputs:inputs,componentState:{},componentOutputs:{}}))}p.boards=[b];p.resourceIds=rs.map(r=>r.id);p.componentLinks=[];u89Validate(p,rs);return {p,rs}}
// Keep the original direct edit path from silently overwriting published snapshots.
const rc16Edit=v6EditComponentDialog;v6EditComponentDialog=function(r){if(r?.componentManifest?.id?.startsWith('wk.release.'))return k31Form(r);return rc16Edit(r)};
function rc16Open(){if(preview)return;let workspace=rc15Compile(rc15Session||rc15Default()),doc=workspace.documents[0],selected='',root=el('div',{class:'rc16root stack'}),left=el('div',{class:'rc16panel stack'}),right=el('div',{class:'rc16panel stack'}),msg=el('p',{class:'muted','aria-live':'polite'}),close=modal('版本化全局组件库',root);function draw(){let docs=workspace.documents,sel=selectInput(docs.map(x=>[x.id,x.title]),doc.id,v=>{doc=docs.find(x=>x.id===v);draw()}),family=el('input',{value:'my-component','aria-label':'组件族 ID'}),version=el('input',{value:'1.0.0','aria-label':'发布版本'}),file=el('input',{type:'file',accept:'.json'});left.replaceChildren(el('strong',{text:'从工作台发布快照'}),field('源应用',sel),field('组件族 ID',family),field('发布版本',version),el('small',{text:'发布生成独立 HTML 快照，同版本不同内容禁止覆盖。多组件模板仅发布主应用。'}),btn('发布到全局库',()=>{try{let q=rc16Snapshot(doc,family.value,version.value),r=u97Named('发布版本组件','创作',()=>rc16Publish(q));selected=r.id;draw();msg.textContent='已发布 '+r.componentManifest.id+' @ '+r.componentManifest.version}catch(e){msg.textContent=e.message}},'primary'),btn('导出版本组件包',()=>{try{let q=rc16Snapshot(doc,family.value,version.value);download(new Blob([JSON.stringify(q,null,2)],{type:'application/json'}),family.value+'-'+version.value+'.wkrelease.json')}catch(e){msg.textContent=e.message}}),el('details',{},el('summary',{text:'导入版本组件包'}),file));file.onchange=async()=>{try{let f=file.files[0];if(!f||f.size>5000000)throw Error('文件过大');let q=rc16Validate(JSON.parse(await f.text())),r=u97Named('导入版本组件','创作',()=>rc16Publish(q));selected=r.id;draw();msg.textContent='已注册版本组件'}catch(e){msg.textContent=e.message}};let items=rc16Catalog(),list=el('div',{class:'stack'});right.replaceChildren(el('strong',{text:'已发布全局组件 · '+items.length}),list);for(let r of items)list.append(btn(r.componentManifest.title+' @ '+r.componentManifest.version,()=>{selected=r.id;draw()},r.id===selected?'primary':''));let r=items.find(x=>x.id===selected)||items[0];if(r){selected=r.id;let m=r.componentManifest,usage=k31Usage(r),other=items.filter(x=>x.id!==r.id&&x.componentManifest.id===m.id);right.append(el('h3',{text:m.id+' @ '+m.version}),el('p',{text:'输入 '+m.inputs.length+' · 输出 '+m.outputs.length+' · 引用 '+usage.reduce((s,x)=>s+x.count,0)}),btn('插入现有知识包',()=>k31Target(r)),btn('预览与端口检查',()=>k31LabOpen(r)),btn('新建版本（保留旧版）',()=>k31Form(r)),btn('导出 HTML 快照',()=>download(new Blob([v6DecodeHtmlData(r.data)],{type:'text/html'}),r.name)),btn('组合两个独立实例',()=>{try{let out=u97Named('创建复用组件组合','创作',()=>u89Commit(rc16Compose(m.title+' · 双实例',[{resource:r},{resource:r}])));close();enterPack(out.p.id)}catch(e){msg.textContent=e.message}}));right.append(k31UsagePanel(usage,'当前版本'));if(other.length)right.append(rc16ComparePanel(r,other))}else right.append(el('p',{class:'muted',text:'先从工作台发布一个组件快照。'}))}root.append(el('h2',{text:'全局组件与版本 · RC16'}),el('div',{class:'rc16grid'},left,right),msg);draw()}
ksRegisterLegacyTool('appRC16','版本化全局组件库',rc16Open);/* Intermediate home rendering removed: final RC24 layout owns visible entries. */u94Titles.add('版本化全局组件库');
