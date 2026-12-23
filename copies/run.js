#!/usr/bin/env node
/* Copy Tracker's checker, run by .github/workflows/copies.yml.
 *
 *   node copies/run.js check   reads the Drive folder once and saves the list for the page
 *   node copies/run.js watch   the same every 15 minutes for 5 hours, and sends the reminders
 *   node copies/run.js test    sends a test reminder
 *
 * The list (scan.json) and what is marked on the page (marks.json) are in copies/ in the private repository
 * instagram-schedule. This repository is public and so are its run logs: print counts only, never names or ids.
 *
 * Settings (GitHub secrets, all shared with the Instagram scheduler and the daily assistant):
 *   GOOGLE_SERVICE_ACCOUNT, SCHEDULE_REPO_TOKEN, and for reminders GMAIL_ADDRESS + GMAIL_APP_PASSWORD, NTFY_TOPIC
 */
'use strict';
const crypto = require('crypto'), path = require('path');
const { spawnSync } = require('child_process');
const C = require('./core.js');

const DATA = 'https://api.github.com/repos/dikshabhargava31-ops/instagram-schedule/contents/copies';
const FOLDER = 'application/vnd.google-apps.folder';
const WATCH_HOURS = 5, EVERY_MIN = 15, AWAKE_FROM = 5, AWAKE_TO = 21;   // India time

class DriveError extends Error {}

async function retry(fn) {
  for (let i = 1; ; i++) {
    try { return await fn(); } catch (e) {
      if (i >= 3 || e.final) throw e;
      await new Promise(r => setTimeout(r, i * 3000));
    }
  }
}

// ------------------------------------------------------------------ saved files (GitHub)

async function gh(url, opts = {}) {
  const r = await fetch(url, { ...opts, headers: { Accept: 'application/vnd.github+json', 'User-Agent': 'copy-tracker', Authorization: 'Bearer ' + process.env.SCHEDULE_REPO_TOKEN, ...opts.headers } });
  if (!r.ok) throw Object.assign(new Error('GitHub said ' + r.status), { status: r.status, final: r.status < 500 });
  return r;
}

/** { marks, scan, sha } where sha is scan.json's, needed to replace it. */
async function load() {
  const list = await retry(() => gh(DATA)).then(r => r.json(), e => { if (e.status === 404) return []; throw e; });
  const read = async name => {
    if (!list.some(f => f.name === name)) return {};
    return retry(async () => (await gh(DATA + '/' + name, { headers: { Accept: 'application/vnd.github.raw+json' } })).json());
  };
  return { marks: await read('marks.json'), scan: await read('scan.json'), sha: (list.find(f => f.name === 'scan.json') || {}).sha };
}

async function save(scan, sha) {
  const body = { message: 'Copy Tracker: update the list from Drive', content: Buffer.from(JSON.stringify(scan)).toString('base64'), sha };
  await gh(DATA + '/scan.json', { method: 'PUT', body: JSON.stringify(body) });
}

// ------------------------------------------------------------------ Google Drive (read-only robot account)

const auth = { token: '', until: 0 };
function robot() {
  try { return JSON.parse(process.env.GOOGLE_SERVICE_ACCOUNT); } catch (_) { throw new DriveError('The robot Google account is not set up (instagram/README.md, "Connect Drive").'); }
}
async function token() {
  if (auth.token && Date.now() < auth.until) return auth.token;
  const key = robot(), now = Math.floor(Date.now() / 1000), b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url');
  const uri = key.token_uri || 'https://oauth2.googleapis.com/token';
  const text = b64({ alg: 'RS256', typ: 'JWT' }) + '.' + b64({ iss: key.client_email, scope: 'https://www.googleapis.com/auth/drive.readonly', aud: uri, iat: now, exp: now + 3600 });
  const assertion = text + '.' + crypto.sign('RSA-SHA256', Buffer.from(text), key.private_key).toString('base64url');
  const r = await fetch(uri, { method: 'POST', body: new URLSearchParams({ grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer', assertion }) });
  if (!r.ok) throw new DriveError('Google refused the robot account (' + r.status + ').');
  const d = await r.json();
  Object.assign(auth, { token: d.access_token, until: Date.now() + (d.expires_in - 120) * 1000 });
  return auth.token;
}

async function drive(pathname, params) {
  return retry(async () => {
    const r = await fetch('https://www.googleapis.com/drive/v3/' + pathname + '?' + new URLSearchParams({ supportsAllDrives: 'true', ...params }), { headers: { Authorization: 'Bearer ' + await token() } });
    if (r.ok) return r.json();
    if (r.status === 404) throw Object.assign(new DriveError('The robot account can’t open the copies folder. In Drive, share the folder with it as a Viewer.'), { final: true });
    throw new DriveError('Google Drive said ' + r.status + '.');
  });
}

async function children(id) {
  const out = [];
  let pageToken;
  do {
    const r = await drive('files', {
      q: `'${id}' in parents and trashed = false and (mimeType = '${FOLDER}' or mimeType = 'application/pdf' or mimeType contains 'image/')`,
      fields: 'nextPageToken, files(id, name, mimeType, createdTime)', pageSize: '1000', includeItemsFromAllDrives: 'true', ...(pageToken ? { pageToken } : {}),
    });
    out.push(...r.files);
    pageToken = r.nextPageToken;
  } while (pageToken);
  return out;
}

/** Everything under the main folder, as { folders, files } (core.js says how they are written). */
async function readDrive(rootId, list = children) {
  const folders = [[rootId, 'Main folder', -1]], files = [], seen = new Set([rootId]);
  for (let from = 0; from < folders.length;) {
    const batch = folders.slice(from, from + 8);   // eight folders at a time
    const found = await Promise.all(batch.map(f => list(f[0])));
    found.forEach((items, i) => items.sort((a, b) => a.name.localeCompare(b.name) || (a.id < b.id ? -1 : 1)).forEach(f => {
      if (f.mimeType === FOLDER) {
        if (!C.SETTINGS.IGNORE_FOLDERS.test(f.name.trim()) && !seen.has(f.id)) { seen.add(f.id); folders.push([f.id, f.name, from + i]); }
      } else if (!C.SETTINGS.IGNORE_FILES.test(f.name)) files.push([f.id.slice(-12), f.name, from + i, Date.parse(f.createdTime)]);
    }));
    from += batch.length;
  }
  return { folders, files };
}

// ------------------------------------------------------------------ one check

function send(title, text) {
  const r = spawnSync('python3', [path.join(__dirname, 'notify.py'), title], { input: text, stdio: ['pipe', 'inherit', 'inherit'] });
  return r.status === 0;
}

/** Reads Drive and saves the list when it changed (or `always`, or once an hour so the page can show it is alive). */
async function check({ remind = false, always = false, io = { load, save, readDrive, send, robot: () => robot().client_email } } = {}) {
  for (let attempt = 1; ; attempt++) {
    const { marks, scan: old, sha } = await io.load(), now = Date.now();
    if (!marks.folder) { console.log('No folder yet: open Copy Tracker and paste the Drive folder link.'); return false; }
    const scan = { ...old, error: '' };
    try {
      scan.robot = io.robot();
      Object.assign(scan, await io.readDrive(marks.folder));
      scan.readAt = now;
    } catch (e) {
      if (!(e instanceof DriveError)) throw e;
      scan.error = e.message;
      console.log(e.message);
    }
    C.remember(scan, marks, now);
    const told = Object.fromEntries(Object.entries(old.told || {}).filter(([, at]) => now - at < 60 * C.DAY));
    const tests = C.readTests(scan, marks, now);
    const note = remind && !scan.error ? C.reminder(tests, marks, told, now) : null;
    scan.told = { ...told, ...Object.fromEntries((note ? note.keys : []).map(k => [k, now])) };
    const core = s => JSON.stringify([s.folders, s.files, s.seen, s.told, s.error, s.robot]);
    if (always || core(scan) !== core(old) || now - (old.readAt || 0) > C.HOUR) {
      // Saved before sending, so two runs at once can't both send the same reminder.
      try { await io.save(scan, sha); } catch (e) {
        if ((e.status === 409 || e.status === 422) && attempt < 4) continue;
        throw e;
      }
    }
    const open = tests.filter(t => !t.hidden && t.status !== 'sent');
    console.log(`${tests.length} tests, ${open.length} pending, ${open.filter(t => t.late).length} late.`);
    if (note && !io.send(note.title, note.text)) {
      console.log('The reminder could not be sent; the next check tries again.');
      const again = await io.load();
      note.keys.forEach(k => delete again.scan.told[k]);
      await io.save(again.scan, again.sha);
    }
    return true;
  }
}

async function main() {
  const mode = process.argv[2] || 'check';
  if (mode === 'test') process.exit(send('Test copies: 1 due soon (sample)', '⏰ DUE SOON\n\nSample test\n3 of 8 copies left to check. Send by today, 6 pm') ? 0 : 1);
  if (mode === 'check') { await check({ always: true }); return; }
  const awake = () => { const h = new Date(Date.now() + C.IST).getUTCHours(); return h >= AWAKE_FROM && h < AWAKE_TO; };
  const end = Date.now() + WATCH_HOURS * C.HOUR;
  let failed = 0;
  for (;;) {
    try { if (!await check({ remind: true })) return; failed = 0; } catch (e) {
      console.log('This check failed: ' + e.message);
      if (++failed >= 4) throw e;
    }
    if (!awake()) return;
    if (Date.now() + EVERY_MIN * 60e3 > end) break;
    await new Promise(r => setTimeout(r, EVERY_MIN * 60e3));
  }
  // GitHub can go hours without starting a timed run, so a finished watch starts the next one.
  const r = await fetch(`https://api.github.com/repos/${process.env.GITHUB_REPOSITORY}/actions/workflows/copies.yml/dispatches`, {
    method: 'POST', headers: { Accept: 'application/vnd.github+json', 'User-Agent': 'copy-tracker', Authorization: 'Bearer ' + process.env.GITHUB_TOKEN },
    body: JSON.stringify({ ref: 'main', inputs: { mode: 'watch' } }) });
  console.log(r.ok ? 'Started the next watch.' : 'Could not start the next watch (' + r.status + ').');
}

module.exports = { check, readDrive, DriveError };
if (require.main === module) main().catch(e => { console.error(e.message); process.exit(1); });
