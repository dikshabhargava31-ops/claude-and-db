// Renders each .ad in ads.html to renders/<id>.png at 1080x1350.
// Usage: node render.js "Brand Name"
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const brand = process.argv[2];
  const out = path.join(__dirname, 'renders');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 1400 }, deviceScaleFactor: 1 });
  const url = 'file://' + path.join(__dirname, 'ads.html') + (brand ? '?brand=' + encodeURIComponent(brand) : '');
  await page.goto(url);
  await page.evaluate(() => document.fonts.ready);
  for (const el of await page.$$('.ad')) {
    const id = await el.getAttribute('id');
    await el.screenshot({ path: path.join(out, id + '.png') });
    console.log('wrote', id);
  }
  await browser.close();
})();
