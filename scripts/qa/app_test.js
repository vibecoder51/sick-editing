const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 420, height: 860 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForTimeout(2500);
  await p.click('.reel .stage'); await p.waitForTimeout(1500);
  await p.fill('.reel .scrub input[type=range]', '7.5'); await p.waitForTimeout(800);
  await p.click('.reel .scrub button[aria-label="One frame forward"]'); await p.waitForTimeout(500);
  const tc = await p.textContent('.reel .tc'); console.log('timecode', tc);
  await p.click('.reel .scrub button[aria-label="Put this moment into my note"]');
  console.log('note', await p.inputValue('.reel textarea'));
  await p.screenshot({ path: '/path/to/work/chk/app.png' });
  console.log('errors', errs); await b.close();
})();
