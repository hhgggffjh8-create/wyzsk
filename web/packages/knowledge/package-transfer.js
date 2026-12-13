// The same author-provided guide appears on both sides of a transfer. Never
// render package markup or run a component just to explain a learning task.
function ksLearningGuide(p, {expanded = false} = {}) {
  const learning = p?.learning;
  if (learning?.enabled !== true) return null;
  const rows = [
    ['学习目标', learning.goals],
    ['如何学习', learning.study],
    ['如何应用', learning.application]
  ].filter(([, value]) => typeof value === 'string' && value.trim());
  if (!rows.length) return null;

  const heading = ['作者的学习导览'];
  if (['基础', '中级', '进阶'].includes(learning.difficulty)) heading.push(learning.difficulty);
  if (Number.isFinite(learning.minutes) && learning.minutes > 0) {
    heading.push('预计 ' + learning.minutes + ' 分钟');
  }
  const body = el('div', {
    role: 'region', 'aria-label': '学习导览内容', tabindex: '0',
    style: {maxHeight: 'min(28vh, 14rem)', overflowY: 'auto', overflowWrap: 'anywhere'}
  });
  for (const [title, value] of rows) {
    body.append(el('strong', {text: title}), el('p', {
      text: value.trim(), dir: 'auto', style: {whiteSpace: 'pre-wrap', margin: '4px 0 10px'}
    }));
  }
  const guide = el('details', {style: {minWidth: '0'}},
    el('summary', {text: heading.join(' · '), style: {
      minHeight: '44px', padding: '10px 0', cursor: 'pointer', fontWeight: '600'
    }}), body);
  guide.open = expanded;
  return guide;
}

// Reuse schema 1 and the existing project transaction; no new storage or sync format.
const {ksTransferCard, ksTransferEntry, m34Import, ksCopyLabels, ksCopyBadge} = (function installPackageTransfer() {
  const panel = () => el('div', {
    class: 'stack', style: {overflowWrap: 'anywhere', minWidth: '0'},
    // The file picker and consent checkbox are not unsaved document edits.
    oninput: event => event.stopPropagation()
  });
  const message = (text) => el('p', {text, role: 'status', 'aria-live': 'polite'});

  // Package metadata is file-provided text, not markup or a list of links to visit.
  function fileLabel(value) {
    const text = typeof value === 'string' ? value.trim() : '';
    return text.length > 500 ? text.slice(0, 500) + '…（仅显示开头）' : text;
  }

  function reviewList(title, hint, items, describe) {
    const list = el('ol', {style: {paddingInlineStart: '1.5em', margin: '6px 0'}});
    const more = btn('继续查看', appendPage);
    const body = el('div', {
      role: 'region', 'aria-label': title, tabindex: '0',
      style: {maxHeight: 'min(32vh, 16rem)', overflowY: 'auto', overflowWrap: 'anywhere'}
    }, el('small', {text: hint}), list, more);
    const section = el('details', {style: {minWidth: '0'}},
      el('summary', {text: title,
        style: {cursor: 'pointer', minHeight: '44px', padding: '10px 0'}}), body);
    function appendPage() {
      const start = list.childElementCount;
      for (const item of items.slice(start, start + 12)) {
        const [kind, name] = describe(item);
        list.append(el('li', {style: {marginBottom: '6px'}},
          el('strong', {}, el('bdi', {text: kind}), '：'), el('bdi', {text: name})));
      }
      if (list.childElementCount === items.length) more.remove();
      else more.textContent = '继续查看（剩余 ' + (items.length - list.childElementCount) + ' 项）';
    }
    section.addEventListener('toggle', () => {
      if (section.open && !list.childElementCount) appendPage();
    });
    return section;
  }

  function externalEntry(item) {
    const name = fileLabel(item?.name) || fileLabel(item?.id) || fileLabel(item) || '未注明名称';
    if (item?.kind === '学习前置知识') return ['前置知识（建议先学）', name];
    if (item?.kind === '跨包知识关系（未打包）') return ['跨包关系（未打包）', name];
    return ['其他声明', name];
  }

  function componentEntry(resource) {
    const manifest = resource.componentManifest;
    const title = fileLabel(manifest?.title) || '未注明组件名';
    const name = fileLabel(resource.name);
    const version = fileLabel(manifest?.version);
    return [title, (name ? '文件 ' + name : '未注明文件名') + ' · ' +
      (version ? '声明版本 ' + version : '未声明版本')];
  }

  function sizeLabel(bytes) {
    if (!Number.isSafeInteger(bytes) || bytes < 0) return '未知';
    const exact = bytes.toLocaleString('zh-CN') + ' 字节';
    return bytes < 1024 ? exact : u66Fmt(bytes) + '（' + exact + '）';
  }

  function appendSizes(details, {rs, manifest, legacy}, fileBytes) {
    details.append(el('strong', {text: '实际文件：' + sizeLabel(fileBytes)}));
    if (legacy || manifest.schema !== 1 || !Array.isArray(manifest.files)) {
      details.append(el('small', {text: '无可移植清单，资源原始大小未知。'}));
      return;
    }
    // Both paths already have schema-1 sizes. Never decode resource data for this preview.
    const sizes = new Map(manifest.files.map(file => [file.path, file.size]));
    const assets = rs.map(r => ({r, size: sizes.get('resources/' + r.id + '.bin')}));
    if (assets.some(a => !Number.isSafeInteger(a.size) || a.size < 0)) {
      details.append(el('small', {text: '资源大小信息不全，未计算合计。'}));
      return;
    }
    const total = assets.reduce((sum, a) => sum + a.size, 0);
    const label = '资源原始合计：' + sizeLabel(total);
    if (!assets.length) {
      details.append(el('small', {text: label}));
      return;
    }
    const largest = assets.sort((a, b) => b.size - a.size).slice(0, 3);
    details.append(reviewList(label,
      '按清单统计解包后的资源，不含工程数据和索引。以下为最大的 ' + largest.length + ' 项：',
      largest, ({r, size}) => [fileLabel(r.name) || fileLabel(r.id) || '未命名资源', sizeLabel(size)]));
  }

  function review(model, fileBytes, label, action, run) {
    const {p, rs, manifest} = model;
    const components = rs.filter(r => r.kind === 'component');
    const details = panel();
    details.append(
      el('strong', {text: p.title}),
      el('span', {text: p.boards.length + ' 张画板 · ' + rs.length + ' 项资源 · ' +
        components.length + ' 个 HTML 组件'})
    );
    appendSizes(details, model, fileBytes);
    if (components.length) {
      details.append(reviewList('查看 HTML 组件名称和版本',
        '仅显示文件声明，不会打开组件。名称和版本不能证明来源可信。', components, componentEntry));
    }
    if (manifest.omitted.length) {
      details.append(el('small', {text: '未包含的模块：' + manifest.omitted.join('、')}));
    }
    if (manifest.external.length) {
      details.append(reviewList('包外内容（不会自动下载） · ' + manifest.external.length + ' 项',
        '按文件声明列出，未检查本机是否已有这些内容。', manifest.external, externalEntry));
    }
    const guide = ksLearningGuide(p, {expanded: true});
    if (guide) details.append(guide);
    const submit = btn(action, () => {
      if (ack.checked && details.isConnected) return run();
    }, 'primary');
    const ack = el('input', {type: 'checkbox'});
    submit.disabled = true;
    ack.onchange = () => { submit.disabled = !ack.checked; };
    details.append(el('label', {
      style: {display: 'flex', alignItems: 'center', gap: '10px', minHeight: '44px'}
    }, ack, el('span', {text: label})), submit);
    return details;
  }

  async function exportForLearning(p) {
    if (p !== pack() || preview || v8Report(p).issues.some(x => x.level === 'error')) {
      return toast('请返回当前工程并修复阻断问题');
    }
    const status = message('正在打包画板和依赖资源…');
    const root = panel();
    root.append(status);
    const close = modal('导出到手机', root);
    try {
      const {model, blob, manifest} = await u89Encode(p, state.resources);
      if (!root.isConnected) return;
      status.textContent = '把文件传到手机，在知识馆点「导入知识包」。只导出当前工程的可移植内容，不是全馆备份。';
      root.append(review({...model, manifest}, blob.size, '我已核对导出范围和可分享的内容', '下载 .kspkg', () => {
        download(blob, safeName(model.p.title) + '.kspkg');
        close();
      }));
    } catch (error) {
      status.textContent = '未能生成文件：' + error.message;
    }
  }

  // Keep ZIP, HTML and whole-library backup as separate, unchanged choices.
  function ksTransferCard(p) {
    return el('article', {}, el('h3', {text: '手机学习包'}),
      el('p', {text: '带校验的 .kspkg 供手机导入。可在「学习设置」填写导览。'}),
      btn('导出到手机', () => exportForLearning(p), 'primary'));
  }

  const declared = value => typeof value === 'string' ? value.trim() : '';
  const invisibleControls = /[\u0000-\u001f\u007f-\u009f\u061c\u200b-\u200f\u2028-\u202e\u2060-\u2069\ufeff]/g;

  // Build from the whole library, not a search result, favorites or recency order.
  // Labels are display-only. Navigation and progress still use the exact package ID.
  function ksCopyLabels(packages) {
    const groups = new Map();
    for (const p of packages) {
      const title = declared(p.title);
      if (!title) continue;
      if (!groups.has(title)) groups.set(title, []);
      groups.get(title).push(p);
    }
    const labels = new Map();
    for (const same of groups.values()) {
      if (same.length < 2) continue;
      const counts = new Map(), codes = new Map();
      for (const p of same) {
        const version = declared(p.version);
        counts.set(version, (counts.get(version) || 0) + 1);
      }
      for (const p of same) {
        const version = declared(p.version);
        // Keep file-provided labels bounded and prevent directional controls hiding the code.
        const chars = Array.from(version.slice(0, 66));
        const shown = chars.slice(0, 32).join('').replace(invisibleControls, '').replace(/\s+/g, ' ').trim();
        const parts = [shown ? '版本 ' + shown + (chars.length > 32 ? '…' : '') : '未声明版本'];
        if (!shown || shown !== version || counts.get(version) > 1) {
          // A local mnemonic, never a content fingerprint or proof of authenticity.
          const code = rc42Checksum(String(p.id)).slice(0, 6).toUpperCase();
          const n = (codes.get(code) || 0) + 1;
          codes.set(code, n);
          parts.unshift('本机 #' + code + (n > 1 ? '-' + n : ''));
        }
        labels.set('p:' + p.id, parts.join(' · '));
      }
    }
    return labels;
  }

  function ksCopyBadge(label) {
    return label ? el('small', {text: label, dir: 'ltr',
      style: {fontSize: '12px', fontWeight: '600', overflowWrap: 'anywhere', minWidth: '0'}}) : null;
  }

  function showExistingCopies(details, incoming) {
    // Compare the actual declarations, not a clipped label or the manifest version fallback.
    const title = declared(incoming.title);
    if (!title) return;
    const same = state.packages.filter(p => declared(p.title) === title);
    if (!same.length) return;
    const notice = el('p', {class: 'notice', role: 'note'}, '本机已有 ' + same.length + ' 份同名知识包。');
    const version = declared(incoming.version);
    if (version) {
      const count = same.filter(p => declared(p.version) === version).length;
      notice.append('其中 ' + count + ' 份与文件声明的版本 ',
        el('bdi', {text: fileLabel(version)}), ' 相同。');
    } else {
      notice.append('此文件未声明版本。');
    }
    notice.append('同名同版本不代表内容相同。继续导入会新增独立副本，不会覆盖原作品或合并笔记。');
    details.append(notice);
  }

  function m34Import() {
    const root = panel();
    const file = el('input', {
      type: 'file', accept: '.kspkg,.zip,.wkpack,application/zip,application/octet-stream',
      'aria-label': '选择知识包文件', style: {width: '100%', maxWidth: '100%'}
    });
    const status = message('选择电脑导出的 .kspkg 文件，也支持旧版工程 ZIP。');
    const details = panel();
    root.append(file, status, details);
    const close = modal('导入知识包', root);
    const cancel = root.closest('.modal').querySelector('.u42dialogfoot button');
    let request = 0;
    file.onchange = async () => {
      const current = ++request;
      const selected = file.files[0];
      details.replaceChildren();
      if (!selected) {
        status.textContent = '请选择知识包文件。';
        return;
      }
      status.textContent = '正在检查文件，尚未写入知识馆…';
      try {
        const model = await u89Decode(selected);
        if (current !== request || !root.isConnected) return;
        if (model.legacy && /\.kspkg$/i.test(selected.name)) {
          throw Error('缺少 .kspkg 完整性清单，请重新导出。');
        }
        status.textContent = model.legacy ?
          '旧版 ZIP 无 SHA-256 清单，仅导入兼容内容。保留完整工程请用电脑端「导入知识包 ZIP」。' :
          'SHA-256 校验通过。校验不代表来源可信，学习时可能运行交互脚本。';
        showExistingCopies(details, model.p);
        details.append(review(model, selected.size, '我信任文件来源，已核对脚本风险和导入范围',
          '导入独立副本', () => saveCopy(model)));
      } catch (error) {
        if (current === request) status.textContent = '未导入：' + error.message;
      }
    };

    async function saveCopy(model) {
      let id;
      try {
        id = u89Commit(model).p.id;
      } catch (error) {
        status.textContent = '未导入：' + error.message;
        return;
      }
      // Replace the confirmation immediately. Retries only flush the original copy.
      file.remove();
      details.replaceChildren();
      clearTimeout(saveTimer);
      if (cancel) cancel.textContent = '返回知识馆';
      if (screen === 'home' && wk13Role === 'learn') render();
      await persist(id);
    }

    async function persist(id) {
      details.replaceChildren();
      status.textContent = '正在保存到本机…';
      const saved = await v8Flush();
      if (!root.isConnected) {
        if (!saved) toast('知识包尚未保存到本机，请保留原文件');
        return;
      }
      const p = state.packages.find(q => q.id === id);
      if (!p) {
        status.textContent = '未找到导入的副本，请返回知识馆确认。';
        return;
      }
      if (!saved) {
        status.textContent = '副本暂在内存中，尚未保存到本机。请保留原文件。' + r26Status;
        details.append(btn('重试保存', () => persist(id), 'primary'));
        return;
      }
      status.textContent = '《' + p.title + '》已保存到本机，原有知识包不变。';
      const copy = ksCopyLabels(state.packages).get('p:' + id);
      if (copy) {
        status.append(el('br'), '本次导入：',
          el('bdi', {text: copy, dir: 'ltr', style: {fontWeight: '600', userSelect: 'text'}}),
          el('br'), '回到知识馆，切到「知识」后可搜索上面的标识。');
      }
      details.append(btn('开始学习', () => {
        close();
        wk13Read(p, {restart: true});
      }, 'primary'));
    }
  }

  // In Tools the same action already has a dedicated entry.
  function ksTransferEntry(intro, page) {
    const count = intro.querySelector('.v41mobilecount');
    count.hidden = page !== 'tools';
    const entry = intro.querySelector('button');
    if (page === 'tools') entry?.remove();
    else if (!entry) intro.append(btn('导入知识包', m34Import));
  }

  return {ksTransferCard, ksTransferEntry, m34Import, ksCopyLabels, ksCopyBadge};
})();
