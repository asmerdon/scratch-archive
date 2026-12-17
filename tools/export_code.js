// Saves Arcade828's scripts as scratchblocks text: site/code/<id>.json (for the page) and raw/code/<id>.txt (plain text).
// The archive server must be running (Scratch Archive.exe). Usage: node export_code.js [user]
const fs = require('fs'), path = require('path'), puppeteer = require('puppeteer-core');
const { toScratchblocks } = require('parse-sb3-blocks');
const ROOT = path.resolve(__dirname, '..'), user = process.argv[2] || 'Arcade828';
const ids = JSON.parse(fs.readFileSync(`${ROOT}/raw/accounts/${user}/projects.json`, 'utf8')).map(p => p.id);
fs.mkdirSync(`${ROOT}/site/code`, { recursive: true }); fs.mkdirSync(`${ROOT}/raw/code`, { recursive: true });
(async () => {
  const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--mute-audio'] });
  for (const id of ids) {
    const g = await b.newPage();
    await g.goto(`http://localhost:8311/projects/${id}.html`);
    await g.waitForFunction(() => document.body.dataset.player, { timeout: 90000 });
    const p = JSON.parse(await g.evaluate(() => player.vm.toJSON()));  // project as loaded, before running
    let txt = `${p.targets.length - 1} sprites. Saved from project ${id}.\n`, n = 0, fail = 0;
    const sprites = p.targets.map(t => {
      const tops = Object.entries(t.blocks).filter(([, x]) => x && x.topLevel && !Array.isArray(x) && !x.shadow);
      tops.sort(([, a], [, c]) => (a.y - c.y) || (a.x - c.x));  // read top to bottom, as laid out by the author
      // Empty input slots make the converter fail, so drop them; the drawing shows an empty slot anyway.
      for (const x of Object.values(t.blocks)) if (x && x.inputs) for (const [k, v] of Object.entries(x.inputs)) if (v[1] == null) delete x.inputs[k];
      const scripts = tops.map(([k]) => {
        n++;
        try { return toScratchblocks(k, t.blocks, 'en', { tabs: '  ' }); } catch (e) {
          try {  // a loose reporter lying on its own: convert it inside a "say" block, then unwrap it
            t.blocks['_wrap'] = { opcode: 'looks_say', next: null, parent: null, inputs: { MESSAGE: [3, k, [10, '']] }, fields: {}, topLevel: true, shadow: false };
            const s = toScratchblocks('_wrap', t.blocks, 'en', { tabs: '  ' }); delete t.blocks['_wrap'];
            return s.replace(/^say /, '');
          } catch (e2) { fail++; return `// could not convert: ${e.message}`; }
        }
      })
        .filter(s => s.trim());
      txt += `\n==== ${t.isStage ? 'Stage' : t.name} (${scripts.length} scripts) ====\n` + scripts.join('\n\n') + '\n';
      const vars = [...Object.values(t.variables || {}).map(v => v[0]), ...Object.values(t.lists || {}).map(v => v[0] + ' (list)')];
      return { name: t.isStage ? 'Stage' : t.name, stage: !!t.isStage, scripts, vars, costumes: t.costumes.length, sounds: t.sounds.length };
    });
    fs.writeFileSync(`${ROOT}/site/code/${id}.json`, JSON.stringify(sprites));
    fs.writeFileSync(`${ROOT}/raw/code/${id}.txt`, txt);
    console.log(id, await g.title(), `${n} scripts`, fail ? `${fail} FAILED` : '');
    await g.close();
  }
  await b.close();
})();
