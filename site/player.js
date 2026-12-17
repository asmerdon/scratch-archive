// Runs one archived project, offline, in the TurboWarp engine. No editor.
async function loadProject(id, stage) {
  const s = new Scaffolding.Scaffolding();
  s.width = 480; s.height = 360; s.resizeMode = 'preserve-ratio'; s.shouldConnectPeripherals = false;
  s.setup(); s.appendTo(stage);
  const T = s.storage.AssetType, rebuilt = new Set(window.REBUILT || []);
  s.storage.addWebStore([T.ImageVector, T.ImageBitmap, T.Sound], a => {
    const n = `${a.assetId}.${a.dataFormat}`;           // the engine needs absolute addresses
    return location.origin + (rebuilt.has(n) ? '/rebuilt/' : '/raw/assets/') + n;
  });
  const r = await fetch(`/raw/projects/${id}/project.bin`);
  if (!r.ok) throw new Error('This project file is not in the archive');
  await s.loadProject(await r.arrayBuffer());
  const w = (window.WATCHERS || {})[id]; if (w) restoreWatchers(s.vm, w);
  return s;
}
// The engine's Scratch 1 importer drops on-screen counters and lists. Register every variable
// (so show/hide blocks work), then show the ones that were visible, in their original places.
function restoreWatchers(vm, watchers) {
  const R = vm.runtime, mb = R.monitorBlocks, editing = R.getEditingTarget();
  for (const t of R.targets.filter(t => t.isOriginal)) {
    for (const v of Object.values(t.variables)) {
      const list = v.type === 'list'; if (v.type !== '' && !list) continue;
      const field = list ? 'LIST' : 'VARIABLE';
      R.setEditingTarget(t);
      mb.createBlock({ id: v.id, opcode: list ? 'data_listcontents' : 'data_variable', inputs: {}, next: null, parent: null, shadow: false, topLevel: true, isMonitored: false,
        targetId: t.isStage ? null : t.id, fields: { [field]: { name: field, id: v.id, value: v.name, variableType: v.type } } });
      mb.changeBlock({ id: v.id, element: 'checkbox', value: true }, R);
      const w = watchers.find(w => w.name === v.name && !!w.list === list && (w.target ? w.target === t.getName() : t.isStage));
      const m = w && { id: v.id, x: w.x, y: w.y, mode: list ? 'list' : w.mode, ...(list ? { width: w.w, height: w.h } : { sliderMin: w.min, sliderMax: w.max }) };
      if (m) R.requestUpdateMonitor(m);
      else mb.changeBlock({ id: v.id, element: 'checkbox', value: false }, R);
    }
  }
  for (const w of watchers.filter(w => w.builtin)) {  // e.g. the timer readout
    const id = w.builtin.replace('sensing_', '');
    mb.createBlock({ id, opcode: w.builtin, inputs: {}, fields: {}, next: null, parent: null, shadow: false, topLevel: true, isMonitored: false });
    mb.changeBlock({ id, element: 'checkbox', value: true }, R);
    R.requestUpdateMonitor({ id, x: w.x, y: w.y, mode: w.mode });
  }
  R.setEditingTarget(editing);
}
function initPlayer(id) {
  const $ = q => document.querySelector(q), box = $('#player'), cover = $('#cover'), msg = $('#covermsg');
  const ready = loadProject(id, $('#stage')).then(s => { window.player = s; document.body.dataset.player = 'ready'; msg.textContent = ''; return s; },
    e => { document.body.dataset.player = 'error'; msg.textContent = 'Could not load: ' + (e && e.message || e); console.error(e); throw e; });
  ready.catch(() => {});
  const go = () => ready.then(s => { cover.hidden = true; s.greenFlag(); const c = $('#stage canvas'); c && c.focus(); }).catch(() => {});
  cover.onclick = $('#flag').onclick = go;
  $('#stop').onclick = () => ready.then(s => s.stopAll()).catch(() => {});
  $('#full').onclick = () => document.fullscreenElement ? document.exitFullscreen() : box.requestFullscreen();
  document.addEventListener('fullscreenchange', () => setTimeout(() => window.player && player.relayout(), 50));
  // Stop arrow keys and space from scrolling the page while playing.
  addEventListener('keydown', e => { if (cover.hidden && /^(Arrow|Page|Home|End| )/.test(e.key) && !/INPUT|TEXTAREA/.test(e.target.tagName)) e.preventDefault(); });
}
