// Draws stand-in frames for the hero sequence (an open study notebook), so scroll scrubbing can be
// built and tested before the real clips exist. Each frame is clearly
// labelled "Placeholder". Replace them with scripts/extract-frames.sh.
//
// Run from the repository root:  node hero-story/scripts/make-placeholder-frames.js
// Needs Playwright with Chromium.

const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const COUNT = Number(process.env.FRAMES || 150);
const OUT = path.join(__dirname, '..', 'hero-frames');

const drawPage = `
<canvas id="c" width="1600" height="900"></canvas>
<canvas id="m" width="800" height="450"></canvas>
<script>
const c = document.getElementById('c'), x = c.getContext('2d');
const m = document.getElementById('m'), mx = m.getContext('2d');
const clamp = (v) => Math.max(0, Math.min(1, v));
const ease = (p) => p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
const lerp = (a, b, t) => a + (b - a) * t;

function seeded(n) { let s = n * 9301 + 49297; return () => ((s = (s * 9301 + 49297) % 233280) / 233280); }

window.draw = function (i, n) {
  const p = i / (n - 1);                       // 0..1 across the whole story
  const push = ease(clamp(p / 0.33));          // beat 1-2: camera pushes in
  const rise = ease(clamp((p - 0.33) / 0.67)); // beat 2-4: camera rises to top-down
  const warm = clamp((p - 0.72) / 0.28);       // beat 4: light warms

  // Background and desk
  x.fillStyle = '#f4efe6'; x.fillRect(0, 0, 1600, 900);
  const desk = x.createLinearGradient(0, 300, 0, 900);
  desk.addColorStop(0, '#e9dcc6'); desk.addColorStop(1, '#d9c3a0');
  x.fillStyle = desk; x.fillRect(0, lerp(330, 0, rise), 1600, 900);
  x.strokeStyle = 'rgba(150,110,60,.18)'; x.lineWidth = 2;
  for (let k = 0; k < 14; k++) { const yy = lerp(360, 30, rise) + k * 62; x.beginPath(); x.moveTo(0, yy); x.bezierCurveTo(500, yy + 10, 1100, yy - 12, 1600, yy + 4); x.stroke(); }

  // Sheet transform: scale (push-in), tilt (vertical squash = camera elevation), rotation
  const scale = lerp(1, 1.12, push) * lerp(1, 0.96, rise);
  const squash = lerp(0.48, 1, rise);
  const rot = lerp(-9, 0, rise) * Math.PI / 180;
  const W = 470 * scale, H = 665 * scale;
  x.save();
  x.translate(800, lerp(560, 450, rise));
  x.scale(1, squash);
  x.rotate(rot);
  // shadow
  x.shadowColor = 'rgba(60,40,20,.28)'; x.shadowBlur = 40; x.shadowOffsetY = 18;
  x.fillStyle = '#fdfcf8'; x.fillRect(-W / 2, -H / 2, W, H);
  x.shadowColor = 'transparent';
  // ruled lines + margin
  x.strokeStyle = '#c9d6ee'; x.lineWidth = 1.5;
  for (let y = -H / 2 + 60 * scale; y < H / 2 - 20; y += 26 * scale) { x.beginPath(); x.moveTo(-W / 2 + 10, y); x.lineTo(W / 2 - 10, y); x.stroke(); }
  x.strokeStyle = '#e48a8a'; x.lineWidth = 2;
  x.beginPath(); x.moveTo(-W / 2 + 64 * scale, -H / 2); x.lineTo(-W / 2 + 64 * scale, H / 2); x.stroke();
  // handwriting scribbles
  const r = seeded(7); x.strokeStyle = '#27407a'; x.lineWidth = 2.2 * scale; x.lineCap = 'round';
  // beat 2: notes are written in, row by row
  const rowsTotal = Math.floor((H - 96 * scale) / (26 * scale));
  const rowsShown = Math.floor(clamp((p - 0.22) / 0.26) * rowsTotal);
  let row = 0;
  for (let y = -H / 2 + 56 * scale; y < H / 2 - 40; y += 26 * scale, row++) {
    if (row >= rowsShown) break;
    if (row % 6 === 5) continue;
    const len = (0.55 + r() * 0.35) * (W - 110 * scale);
    x.beginPath();
    for (let t = 0; t <= len; t += 4) { const xx = -W / 2 + 76 * scale + t; const yy = y - 6 * scale + Math.sin(t / (5 + r() * 2)) * 4 * scale; t === 0 ? x.moveTo(xx, yy) : x.lineTo(xx, yy); }
    x.stroke();
  }
  // red ticks (beat 3)
  const ticks = Math.floor(clamp((p - 0.5) / 0.22) * 5);
  x.strokeStyle = '#d0342c'; x.lineWidth = 4 * scale;
  for (let k = 0; k < ticks; k++) { const y = -H / 2 + (70 + k * 125) * scale; const xx = W / 2 - 50 * scale; x.beginPath(); x.moveTo(xx - 14 * scale, y); x.lineTo(xx - 4 * scale, y + 12 * scale); x.lineTo(xx + 16 * scale, y - 16 * scale); x.stroke(); }
  // small margin notes (beat 4)
  const notes = clamp((p - 0.76) / 0.18);
  x.lineWidth = 2.2 * scale;
  for (let k = 0; k < 3; k++) {
    const vis = clamp(notes * 3 - k); if (!vis) continue;
    const y = -H / 2 + (150 + k * 190) * scale;
    x.beginPath();
    for (let t = 0; t <= 44 * scale * vis; t += 3) { const xx = -W / 2 + 10 * scale + t; const yy = y + Math.sin(t / 4) * 3 * scale; t === 0 ? x.moveTo(xx, yy) : x.lineTo(xx, yy); }
    x.stroke();
  }
  x.restore();

  // warm evening light (beat 4)
  if (warm > 0) { x.fillStyle = 'rgba(255,170,90,' + (warm * 0.12) + ')'; x.fillRect(0, 0, 1600, 900); }

  // label
  const beat = p < .25 ? 1 : p < .5 ? 2 : p < .75 ? 3 : 4;
  x.fillStyle = 'rgba(30,30,40,.55)'; x.font = '600 22px system-ui, sans-serif';
  x.fillText('PLACEHOLDER  ·  frame ' + String(i + 1).padStart(3, '0') + ' / ' + n + '  ·  beat ' + beat, 36, 864);

  mx.drawImage(c, 0, 0, 800, 450);
  return [c.toDataURL('image/webp', 0.8), m.toDataURL('image/webp', 0.72)];
};
</script>`;

(async () => {
  for (const d of ['desktop', 'mobile']) {
    fs.mkdirSync(path.join(OUT, d), { recursive: true });
    for (const f of fs.readdirSync(path.join(OUT, d))) if (f.endsWith('.webp')) fs.unlinkSync(path.join(OUT, d, f));
  }
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent(drawPage);
  for (let i = 0; i < COUNT; i++) {
    const [big, small] = await page.evaluate(([i, n]) => window.draw(i, n), [i, COUNT]);
    const name = 'f_' + String(i + 1).padStart(4, '0') + '.webp';
    fs.writeFileSync(path.join(OUT, 'desktop', name), Buffer.from(big.split(',')[1], 'base64'));
    fs.writeFileSync(path.join(OUT, 'mobile', name), Buffer.from(small.split(',')[1], 'base64'));
  }
  await browser.close();
  console.log('Wrote ' + COUNT + ' desktop and mobile frames to ' + OUT);
})();
