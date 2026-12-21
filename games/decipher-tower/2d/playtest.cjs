// node playtest.cjs  -> shots/*.png ; plays floor 1 of the built 2D game end to end (needs network for Python)
// Needs Playwright and its Chromium: npm install at the top of the repo, then npx playwright install chromium.
const path = require('path');
const { chromium } = require('playwright');
const FILE = path.resolve(__dirname, '../dist/decipher-tower-2d.html');
require('fs').mkdirSync(path.join(__dirname, 'shots'), { recursive: true });
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, locale: 'en-GB', deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push('pageerror ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); });
  p.on('dialog', d => d.accept());
  const shot = async (n) => { await p.waitForTimeout(350); await p.screenshot({ path: path.join(__dirname, 'shots', `${n}.png`) }); console.log('shot', n); };
  const t0 = Date.now();
  await p.goto('file://' + FILE);
  await shot('01-intro-waking');
  await p.waitForSelector('body[data-stone=ready]', { timeout: 120000 });
  console.log('python ready after', ((Date.now() - t0) / 1000).toFixed(1), 's');
  await p.click('#go');
  const readTab = async (k, pred) => {
    await p.click(`.hot[data-k=${k}]`);
    if (pred) await p.fill('#pred', pred);
    await p.click('#readBtn'); await p.waitForSelector('#copyBtn'); await p.waitForTimeout(1300);
    return (await p.textContent('#res')).replace(/\s+/g, ' ').trim();
  };
  console.log('T1:', await readTab('T1', 'hi 42')); await shot('02-tablet1');
  console.log('T2:', await readTab('T2')); await shot('03-tablet2-lamp');
  console.log('T3:', await readTab('T3', 'x'));
  console.log('T4:', await readTab('T4')); await shot('04-tablet4');
  await p.click('#nbBtn'); await shot('05-notebook-locked');
  await p.click('#nbClose');
  console.log('T5:', await readTab('T5')); await shot('06-tablet5-error');
  await p.click('#nbBtn');
  await p.fill('input[data-g=print]', 'makes the stone say it');
  // wrong attempt twice, then right
  const PICS = ['name', 'print', 'number', 'assign', 'quote'];
  const placeAll = async (order) => { for (let i = 0; i < 5; i++) { await p.click(`.chip[data-g=${order[i]}]`); await p.click(`.pic[data-i="${i}"]`); } };
  await placeAll(['print', 'name', 'number', 'assign', 'quote']); await p.click('#chk'); console.log('try1:', await p.textContent('#verdict'));
  await p.click('.pic[data-i="0"]'); await p.click('.pic[data-i="1"]');
  await placeAll2();
  async function placeAll2() { await p.click('.chip[data-g=print]'); await p.click('.pic[data-i="0"]'); await p.click('.chip[data-g=name]'); await p.click('.pic[data-i="1"]'); }
  await p.click('#chk'); console.log('try2:', await p.textContent('#verdict')); await shot('07-notebook-wrong');
  await p.click('.pic[data-i="0"]'); await p.click('.pic[data-i="1"]');
  await p.click('.chip[data-g=name]'); await p.click('.pic[data-i="0"]'); await p.click('.chip[data-g=print]'); await p.click('.pic[data-i="1"]');
  await p.click('#chk'); await shot('08-notebook-confirmed');
  await p.click('#nbClose');
  await p.click('.hot[data-k=door]'); await shot('09-door');
  const tryCode = async (code, label) => {
    await p.click('.hot[data-k=stone]'); await p.fill('#ed', code); await p.click('#spk'); await p.waitForTimeout(1400);
    const r = (await p.textContent('#res')).replace(/\s+/g, ' ').trim(); console.log(label, '=>', r); return r;
  };
  await tryCode('door = sun', 'A'); await shot('10-stone-nameerror');
  await tryCode('print("hi)', 'B');
  await tryCode('door = “sun”', 'C');
  await tryCode('print("sun")', 'D');
  await tryCode('door = "Sun"', 'E');
  await tryCode('while True:\n    pass', 'F-loop');
  await p.waitForSelector('body[data-stone=waking]', { timeout: 20000 });
  await p.waitForSelector('body[data-stone=ready]', { timeout: 120000 }); await p.waitForTimeout(300);
  console.log('after loop =>', (await p.textContent('#res')).replace(/\s+/g, ' ').trim()); await shot('10b-after-loop');
  await tryCode('door = "sun"', 'G'); await p.waitForTimeout(2200); await shot('11-door-open-done');
  console.log('panel:', (await p.textContent('#panel')).replace(/\s+/g, ' ').trim().slice(0, 300));
  console.log('langBtn present:', !!(await p.$('#langBtn')), ' html lang:', await p.evaluate(() => document.documentElement.lang));
  await p.click('.hot[data-k=T3]'); await shot('13-tablet3');
  await p.click('#nbBtn'); await shot('14-notebook');
  await p.click('#nbClose');
  await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(500); await shot('15-mobile');
  console.log('ERRORS', JSON.stringify(errs));
  await b.close();
})();
