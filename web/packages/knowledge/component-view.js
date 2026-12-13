// Serialized into the learner's player only. Never read, clone, move or reload an
// embedded component: change the geometry of its existing outer container instead.
function ksComponentView({root, action, zoom, panels, onePage, board, layout}) {
  let expanded = null;
  const button = action('放大组件', () => {
    const restore = expanded;
    expanded = restore ? null : {board: board(), left: root.scrollLeft, top: root.scrollTop};
    for (const panel of panels) panel.hidden = true;
    layout();
    root.scrollLeft = restore?.left || 0;
    root.scrollTop = restore?.top || 0;
  });
  button.classList.add('componentView');
  button.setAttribute('aria-controls', 'play');
  const style = document.createElement('style');
  style.textContent = `
    body.u77reader #play.componentView {padding:4px}
    @media (orientation:landscape) and (max-height:550px) {
      #play.singleLabPage ~ .u77nav .u77swipe {display:none}
    }
    #play.componentView :is(.stage,.wrap) {
      transform:none!important; width:100%!important; height:var(--lab-height)!important;
      background:transparent!important; box-shadow:none;
    }
    #play.componentView .stage > .item:not([data-lab]) {display:none!important}
    #play.componentView .stage > .item[data-lab] {
      transform-origin:0 0; transform:scale(var(--lab-scale))!important;
      left:var(--lab-x)!important; top:var(--lab-y)!important;
    }
    body.u77reader .u77actions button.componentView[aria-pressed=true] {
      color:#fff; background:#225f4c; min-height:44px;
    }
  `;
  document.head.append(style);

  function refresh() {
    const boxes = [];
    for (const iframe of root.querySelectorAll('.stage > .item > iframe.componentRuntimeFrame')) {
      const box = iframe.parentElement;
      const w = parseFloat(box.style.width), h = parseFloat(box.style.height);
      if (w > 0 && h > 0) boxes.push({box, w, h});
    }
    if (!boxes.length || expanded?.board !== board()) expanded = null;
    button.hidden = !boxes.length;
    button.textContent = expanded ? '还原画板' : '放大组件';
    button.title = expanded ? '返回原来的画板布局' : '仅显示当前画板的互动组件，保留实验状态';
    button.setAttribute('aria-pressed', String(!!expanded));
    if (zoom) zoom.hidden = !!expanded;
    root.classList.toggle('componentView', !!expanded);
    root.classList.toggle('singleLabPage', !!expanded && onePage);
    if (!expanded) return;

    const width = Math.max(1, root.clientWidth - 8);
    const columns = boxes.length > 1 && width >= 700 ? 2 : 1;
    const gap = 8;
    const cell = (width - (columns - 1) * gap) / columns;
    // A low landscape viewport may need scrolling. Fit a single row vertically
    // when possible without shrinking already-small controls to a thumbnail.
    const height = Math.max(1, root.clientHeight - 8);
    let y = 0;
    for (let i = 0; i < boxes.length; i += columns) {
      let row = 0;
      boxes.slice(i, i + columns).forEach(({box, w, h}, col) => {
        const fit = columns === 2 ? Math.max(1.16, height / h) : 3;
        const factor = Math.min(3, cell / w, fit);
        const x = col * (cell + gap) + (cell - factor * w) / 2;
        box.dataset.lab = '';
        box.style.setProperty('--lab-scale', String(factor));
        box.style.setProperty('--lab-x', x + 'px');
        box.style.setProperty('--lab-y', y + 'px');
        row = Math.max(row, Math.ceil(h * factor));
      });
      y += row + gap;
    }
    root.style.setProperty('--lab-height', Math.max(1, y - gap) + 'px');
  }
  refresh();
  return refresh;
}
