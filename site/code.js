// Read-only "See inside": draws the saved scripts with scratchblocks (Scratch 2 style), one sprite at a time.
async function initCode(id) {
  const box = document.getElementById('code'), tabs = box.querySelector('.codetabs'), out = box.querySelector('.codeout');
  const sprites = await (await fetch(`/code/${id}.json`)).json();
  const show = (i, btn) => {
    tabs.querySelectorAll('button').forEach(b => b.classList.toggle('on', b === btn));
    const s = sprites[i]; out.innerHTML = '';
    const info = document.createElement('p'); info.className = 'codeinfo';
    info.textContent = `${s.scripts.length} script${s.scripts.length === 1 ? '' : 's'}, ${s.costumes} ${s.stage ? 'backdrop' : 'costume'}${s.costumes === 1 ? '' : 's'}, ${s.sounds} sound${s.sounds === 1 ? '' : 's'}` + (s.vars.length ? `. Variables: ${s.vars.join(', ')}` : '');
    out.append(info);
    if (!s.scripts.length) { const p = document.createElement('p'); p.textContent = 'No scripts.'; out.append(p); return; }
    for (const text of s.scripts) {
      const el = document.createElement('pre'); el.className = 'blocks'; el.textContent = text; out.append(el);
      try { scratchblocks.renderMatching('#code pre.blocks:not(.done)', { style: 'scratch2', languages: ['en'] }); } catch (e) { console.error(e); }
      el.classList.add('done');
    }
  };
  sprites.forEach((s, i) => {
    const b = document.createElement('button'); b.textContent = `${s.name} (${s.scripts.length})`; b.onclick = () => show(i, b); tabs.append(b);
  });
  box.querySelector('summary').addEventListener('click', () => { if (!tabs.querySelector('.on')) show(0, tabs.firstChild); }, { once: true });
}
