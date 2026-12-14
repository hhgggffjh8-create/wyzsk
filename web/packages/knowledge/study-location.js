// A position is a learner bookmark, never a completion record or authored package field.
const ksStudy = (() => {
  const key = 'studio.resume77';
  let memoryOnly = false;

  function record(p, id) {
    // Called only for board messages from the active, token-checked reader.
    if (wk13Active?.id !== p.id) return;
    wk13Active.boardId = id;
    const k = wk13Key(p);
    // Keep frequently revisited courses when the existing 300-entry cap is reached.
    delete u77Resume[k];
    u77Resume[k] = id;
    const keys = Object.keys(u77Resume);
    for (const old of keys.slice(0, -300)) delete u77Resume[old];
    try {
      localStorage.setItem(key, JSON.stringify(u77Resume));
      memoryOnly = false;
    } catch {
      memoryOnly = true;
    }
    const host = $('.u77session');
    if (!host) return;
    host.querySelector('.ks-position-warning')?.remove();
    if (memoryOnly) host.prepend(el('small', {
      class: 'ks-position-warning', role: 'status', style: {padding: '4px 10px'},
      text: '未能保存阅读位置，仅本次打开有效。'
    }));
  }

  function pageLabel(p, id) {
    const i = p.boards.findIndex(b => b.id === id);
    return i < 0 ? '' : (i + 1) + ' / ' + p.boards.length + ' · ' + p.boards[i].name;
  }

  function resumeLabel(p) {
    const id = u77ResumeId(p);
    if (!id) return u77Resume[wk13Key(p)] ?
      '上次画板不可直接打开，将从可学习的第一页开始。' : '打开最近的知识包';
    return (memoryOnly ? '本次会话 · ' : '上次读到 ') + pageLabel(p, id);
  }

  function reviewHint(p, id) {
    const resume = u77ResumeId(p);
    if (!resume) return '暂无可用的续读位置';
    if (resume === id) return '续读位置就是这页';
    const index = p.boards.findIndex(b => b.id === resume);
    return '续读位置是第 ' + (index + 1) + ' 页';
  }

  // Plans and reviews point to a learning key and board ID, never a title.
  // Navigation must not rate a review or tick off a plan.
  function targetPage(entry, p, packageTitle, review) {
    const {key, id, due} = entry;
    if (!p) return {title: '原知识包不可用', hint: '知识包已移除或学习设置已变化'};
    const exactBoard = () => typeof id === 'string' && id.length > 0 && p.boards.filter(b => b.id === id).length === 1;
    if (!exactBoard()) return {title: packageTitle, hint: '原画板已移除或标识不唯一'};
    const title = (packageTitle || '未命名知识包') + (review ? ' · 复习目标 ' : ' / ') + pageLabel(p, id);
    if (u77ResumeId(p, id) !== id) return {title, hint: '请按原学习路径解锁此页'};

    const hint = review ? reviewHint(p, id) : '';
    const section = review ? '掌握与复习' : '学习计划';
    const atLibrary = () => screen === 'home' && wk13Role === 'learn' && !preview;
    if (!atLibrary()) return {title, hint: (hint ? hint + ' · ' : '') + '可从知识馆首页的「' + section + '」打开这页'};

    const action = btn('打开这页', () => {
      if (!atLibrary() || u65Runtime.busy || u65Runtime.armed) return toast('请先结束当前操作并返回知识馆');
      const current = review
        ? u78Data.reviews.includes(entry) && entry.due === due && Number.isFinite(due) && due <= Date.now()
        : u78Data.plans.includes(entry);
      if (!current || entry.key !== key || entry.id !== id ||
          u78Pack(key) !== p || state.packages.filter(q => q.id === p.id).length !== 1 ||
          !exactBoard() || u77ResumeId(p, id) !== id) {
        return toast('记录或画板已变化，请重新打开「' + section + '」');
      }
      if (!ks111MayNavigate()) return;
      const box = action.closest('#overlay .u78modal');
      if (!box?.u42Close) return toast('请重新打开「' + section + '」');
      box.u42Close();
      if (box.isConnected) return; // The learner declined to discard unsaved inputs.
      wk13Read(p, {studyBoard: id});
    });
    action.setAttribute('aria-label', '打开这页：' + title);
    return {title, hint, action};
  }

  function planPage(entry, p, packageTitle) {
    return targetPage(entry, p, packageTitle, false);
  }

  function reviewTarget(entry, p, packageTitle) {
    return targetPage(entry, p, packageTitle, true);
  }

  function capture(item) {
    const p = u77Active;
    if (screen !== 'reader' || !p || item?.key !== 'p:' + p.id || wk13Active?.id !== p.id) return null;
    const boardId = wk13Active.boardId;
    const label = pageLabel(p, boardId);
    return label ? {learningKey: wk13Key(p), boardId, label} : null;
  }

  function resolve(n) {
    const p = state.packages.find(q => 'p:' + q.id === n.key);
    if (!p) return {reason: '原知识包已不在本机'};
    if (n.location.learningKey !== wk13Key(p)) return {reason: '学习设置已变更，请从知识馆重新打开'};
    const board = p.boards.find(b => b.id === n.location.boardId);
    if (!board) return {reason: '原画板已不存在'};
    if (board.requiresAnchor) return {reason: '请按原学习路径解锁此页'};
    return {p, label: pageLabel(p, board.id)};
  }

  function noteLink(n, close, hasDraft) {
    if (!n.location || typeof n.location.boardId !== 'string' ||
        typeof n.location.label !== 'string') return null; // Old notes are still readable.
    const {p, label, reason} = resolve(n);
    if (reason) return el('small', {text: n.location.label + ' · ' + reason});
    const position = el('small', {text: '记录位置 ' + label});
    if (screen !== 'reader' && screen !== 'home') return position;
    const here = wk13Active?.id === p.id && wk13Active.boardId === n.location.boardId;
    if (here) return el('small', {text: '当前页 ' + label});
    return el('div', {class: 'stack'}, position,
      screen === 'reader' ? el('small', {text: '跳转会重新加载，临时实验状态不会保留。'}) : null,
      btn('回到这页', () => {
        if (hasDraft()) return toast('请先保存正在填写的记录');
        const target = resolve(n);
        if (target.reason) return toast(target.reason);
        close();
        wk13Read(target.p, {studyBoard: n.location.boardId});
      }));
  }

  // Retain the existing field notebook and its local storage/export format. Only
  // notes made from a running package receive the optional location descriptor.
  function notes(item, snapshot) {
    const location = capture(item);
    const copies = ksCopyLabels(state.packages);
    const root = el('div', {class: 'm34notes stack'});
    const note = el('textarea', {
      placeholder: location ? '记下问题、观察或实验结果' : '记录操作过程、测量结果或现场观察（最多 2000 字）',
      maxlength: '2000', rows: location ? 3 : 5, 'aria-label': '现场记录'
    });
    const title = el('input', {placeholder: '记录标题', value: item?.title || '现场观察', maxlength: '120'});
    const list = el('div', {class: 'stack'});
    const status = el('small', {text: m34StorageText()});
    const hasDraft = () => !!note.value.trim() || title.defaultValue !== title.value;

    // Entries already belong to the selected package and are newest first.
    // Match only the captured board and learning settings, never titles or snapshots.
    const previous = el('details', {style: {minWidth: '0'}});
    function paintPrevious(entries) {
      if (!location) return;
      const last = entries.find(n =>
        n.location?.learningKey === location.learningKey &&
        n.location.boardId === location.boardId && typeof n.note === 'string' && n.note.trim());
      previous.hidden = !last;
      if (!last) {
        previous.open = false;
        previous.replaceChildren();
        return;
      }
      const date = Number.isFinite(last.time) ? new Date(last.time) : null;
      const when = date && Number.isFinite(date.getTime()) ? ' · ' + date.toLocaleString() : '';
      previous.replaceChildren(
        el('summary', {text: '本页上次观察' + when,
          style: {cursor: 'pointer', minHeight: '44px', padding: '10px 0', overflowWrap: 'anywhere'}}),
        el('div', {text: last.note, dir: 'auto', tabindex: '0', role: 'region', 'aria-label': '上次观察原文',
          style: {whiteSpace: 'pre-wrap', overflowWrap: 'anywhere', maxHeight: 'min(24vh, 12rem)', overflowY: 'auto'}})
      );
    }

    // This is the current library label, not a claim about the version at note time.
    // Legacy entries can still match by package key. Never recover a link by title.
    function fieldCopy(n) {
      const label = copies.get(n.key);
      if (!label) return null;
      if (n.location) {
        const p = state.packages.find(q => 'p:' + q.id === n.key);
        if (!p || n.location.learningKey !== wk13Key(p)) return null;
      }
      return ksCopyBadge('本机当前标识：' + label);
    }

    function paint() {
      const entries = m34Data.notes.filter(n => !item || n.key === item.key);
      paintPrevious(entries);
      list.replaceChildren(...entries.map(n => el('article', {class: 'm34note'},
        el('strong', {text: n.title}),
        el('small', {text: new Date(n.time).toLocaleString() + ' · ' + n.app}),
        item ? null : fieldCopy(n),
        el('p', {text: n.note}),
        noteLink(n, close, hasDraft),
        n.snapshot && (!n.location || n.snapshot.learning) ?
          el('pre', {text: JSON.stringify(n.snapshot, null, 2)}) : null,
        btn('删除记录', () => {
          if (!confirm('删除这条现场记录？')) return;
          m34Data.notes = m34Data.notes.filter(x => x.id !== n.id);
          m34Save();
          status.textContent = m34StorageText();
          paint();
        }, 'danger')
      )));
      if (!entries.length) list.append(el('p', {class: 'muted', text: location ? '本知识包暂无笔记。' : '暂无现场记录。'}));
    }

    function add() {
      if (!note.value.trim()) return toast('请填写观察记录');
      if (m34Data.notes.length >= 100) return toast('已达到100条记录，请先导出并删除旧记录');
      let v = null;
      try {
        if (snapshot) {
          v = clone(snapshot());
          if (JSON.stringify(v).length > 16000) throw Error('参数过大，请缩减后记录');
        }
      } catch (error) {
        return toast(error.message);
      }
      m34Data.notes.unshift({
        id: uid(), key: item?.key || 'field', app: item?.title || '独立现场记录',
        title: title.value.trim() || '现场观察', note: note.value.trim(), time: Date.now(),
        snapshot: v, ...(location ? {location} : {})
      });
      m34Save();
      status.textContent = m34StorageText();
      note.value = '';
      title.defaultValue = title.value;
      box.u42MarkClean?.();
      paint();
      toast(m34Stored ? '记录已保存至本机' : '记录已加入当前会话，请导出');
    }

    const hint = location ? '笔记独立保存，不会随知识包导出。' :
      '记录独立于创作工程，不改变知识包或组件。' + (snapshot ? '保存时附带当前可用参数快照。' : '');
    root.append(el('p', {class: 'muted', text: hint}));
    const copy = copies.get(item?.key);
    if (copy) root.append(ksCopyBadge('当前知识包：' + copy));
    if (location) {
      root.append(el('strong', {text: '记录位置 ' + location.label}));
      // Keep the task beside the draft, outside both the saved note and the repainted list.
      const guide = ksLearningGuide(u77Active);
      if (guide) root.append(guide);
      root.append(previous);
    }
    root.append(field('标题', title), field('观察与结果', note),
      el('div', {class: 'row'}, btn('保存记录', add, 'primary'), btn('导出全部记录 JSON', m34ExportNotes)),
      status, list);
    const close = modal(location ? '学习笔记' : '现场实验记录', root, []);
    const box = root.closest('.modal');
    box.classList.add('m34modal');
    paint();
  }

  return {record, resumeLabel, planPage, reviewTarget, notes};
})();
