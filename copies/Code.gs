/**
 * Copy Tracker: watches the Google Drive folder where scanned test copies are uploaded, reminds you
 * until they are checked and sent, and writes the report for management. Setup: copies/README.md.
 *
 * It only reads Drive. What it remembers (what was sent, which reminders went out) is kept in this
 * script's own properties.
 */

// ------------------------------------------------------------------ settings

const SETTINGS = {
  // The main folder that holds one folder per test: paste its link or its id.
  FOLDER: 'PASTE_FOLDER_LINK_HERE',

  // Where your reminders go. Empty: the Google account this runs in. Separate several with commas.
  MY_EMAIL: '',

  // Who the "Email to management" button writes to. Separate several with commas.
  MANAGEMENT_EMAILS: '',

  // Optional pop-up on your phone or laptop through the free ntfy app: your private topic name.
  // These pop-ups carry folder names and counts, never students' names.
  NTFY_TOPIC: '',

  DEADLINE_HOURS: 24,     // copies must reach students this many hours after the test
  TEST_ENDS_AT_HOUR: 18,  // the clock starts at this hour on the test date in the folder's name (18 = 6 pm)
  WARN_HOURS_BEFORE: 6,   // "6 hours left" reminder
  DAILY_SUMMARY_HOUR: 9,  // every morning while anything is pending
  QUIET_FROM_HOUR: 22,    // no messages between these hours
  QUIET_TO_HOUR: 7,

  // Files that aren't students' copies.
  IGNORE_FILES: /(question|test|sample)[\s_-]*paper|answer[\s_-]*key|marking[\s_-]*scheme|model[\s_-]*answer|solution|(marks|score|result)[\s_-]*(summary|sheet)|result[\s_-]*analysis|^qp\b|^\d+bos\d+/i,
  // Folders to leave out completely, with everything inside them.
  IGNORE_FOLDERS: /^teachers?\b.*\bchecked\b|result[\s_-]*analysis/i,
};

// ------------------------------------------------------------------ run these

/** Run once. Asks for permission, starts the 10-minute check and sends a test message. */
function setup() {
  const root = Drive.Files.get(folderId_(), { fields: 'id,name,mimeType', supportsAllDrives: true });
  if (root.mimeType !== FOLDER_TYPE) throw new Error('FOLDER must be a folder, not a file.');
  ScriptApp.getProjectTriggers().forEach(t => {
    if (t.getHandlerFunction() === 'checkDrive') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('checkDrive').timeBased().everyMinutes(10).create();
  withState_(state => {
    // Copies uploaded long before setup are old work: don't raise alarms about them.
    if (!state.start) state.start = Date.now() - 2 * DAY;
  });
  send_('Copy Tracker is on', ['Watching the folder "' + root.name + '".',
    'You will get a message when copies arrive, before the deadline, and when they are late.'], false);
  checkDrive();
}

/** Runs every 10 minutes: looks at Drive and sends whatever message is due. */
function checkDrive() {
  withState_(state => {
    const now = Date.now();
    const tests = readTests_(state, now);
    state.checkedAt = now;
    const due = dueMessages_(tests, state, now);
    if (due) {
      send_(due.subject, due.lines, due.urgent, due.push);
      due.remember();   // only after the message went out, so a failed one is tried again
    }
    forgetOld_(tests, state, now);
  });
}

// ------------------------------------------------------------------ dashboard

function doGet() {
  PropertiesService.getScriptProperties().setProperty('url', ScriptApp.getService().getUrl() || '');
  return HtmlService.createHtmlOutputFromFile('Dashboard').setTitle('Copy Tracker')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

function getDashboard() {
  return withState_(state => dashboard_(state));
}

/** action: sent, unsent, checked, unchecked, hide, show */
function act(testId, action) {
  return withState_(state => {
    const now = Date.now();
    const test = readTests_(state, now).find(t => t.id === testId);
    if (!test) throw new Error('That folder is no longer in Drive.');
    const rec = record_(state, testId);
    if (action === 'sent') {
      test.copies.filter(c => c.checked && !c.sent).forEach(c => { rec.sent[c.key] = now; });
      test.checkedKeys.forEach(k => { if (!rec.sent[k]) rec.sent[k] = now; });
    } else if (action === 'unsent') rec.sent = {};
    else if (action === 'checked') rec.allChecked = now;
    else if (action === 'unchecked') delete rec.allChecked;
    else if (action === 'hide') rec.hidden = true;
    else if (action === 'show') delete rec.hidden;
    else throw new Error('Unknown action');
    return dashboard_(state);
  });
}

/** Sends the report, as you edited it on the dashboard, to MANAGEMENT_EMAILS. */
function emailReport(text) {
  const to = SETTINGS.MANAGEMENT_EMAILS.trim();
  if (!to) throw new Error('Add MANAGEMENT_EMAILS in the settings at the top of Code.gs first.');
  MailApp.sendEmail({ to: to, subject: 'Copy checking report, ' + day_(Date.now()), body: String(text), name: 'Copy Tracker' });
  return to;
}

function dashboard_(state) {
  const now = Date.now();
  const tests = readTests_(state, now);
  return {
    now: now, checkedAt: state.checkedAt || 0, management: SETTINGS.MANAGEMENT_EMAILS.trim(),
    folderUrl: 'https://drive.google.com/drive/folders/' + folderId_(),
    tests: tests.map(t => ({
      id: t.id, name: t.name, url: 'https://drive.google.com/drive/folders/' + t.id, status: t.status,
      total: t.total, checked: t.checked, sent: t.sent, extra: t.extra, late: t.late, hidden: t.hidden,
      manual: t.manual, deadline: t.deadline, due: when_(t.deadline), uploaded: when_(t.uploaded),
      sentAt: t.sentAt ? when_(t.sentAt) : '', dated: t.dated,
      waiting: t.copies.filter(c => !c.checked).map(c => c.name),
    })),
    reports: { today: report_(tests, now, 1), week: report_(tests, now, 7) },
  };
}

// ------------------------------------------------------------------ reading Drive

const FOLDER_TYPE = 'application/vnd.google-apps.folder';
const HOUR = 3600e3, DAY = 24 * HOUR, IST = 5.5 * HOUR;
const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];

function folderId_() {
  const s = SETTINGS.FOLDER.trim(), m = s.match(/folders\/([\w-]{10,})/) || s.match(/[?&]id=([\w-]{10,})/);
  const id = m ? m[1] : s;
  if (!/^[\w-]{10,}$/.test(id) || /^PASTE_/.test(id)) throw new Error('Paste the Drive folder link into FOLDER at the top of Code.gs.');
  return id;
}

/** Everything directly inside any of these folders. */
function children_(ids) {
  const out = [];
  for (let i = 0; i < ids.length; i += 40) {
    const parents = ids.slice(i, i + 40).map(id => "'" + id + "' in parents").join(' or ');
    let pageToken;
    do {
      const r = Drive.Files.list({
        q: '(' + parents + ") and trashed = false and (mimeType = '" + FOLDER_TYPE + "' or mimeType = 'application/pdf' or mimeType contains 'image/')",
        fields: 'nextPageToken, files(id, name, mimeType, createdTime, parents)',
        pageSize: 1000, pageToken: pageToken, supportsAllDrives: true, includeItemsFromAllDrives: true,
      });
      out.push.apply(out, r.files || []);
      pageToken = r.nextPageToken;
    } while (pageToken);
  }
  return out;
}

/** For folders ("Checked Copies") and for files ("Asha_Rao_UT2_checked.pdf"). */
function isChecked_(name) {
  return /\bchecked\b/i.test(name.replace(/_/g, ' ')) && !/\b(un|not|to be)[\s-]*checked\b/i.test(name.replace(/_/g, ' '));
}

/** One entry per folder that holds copies, with what's checked, sent and due. */
function readTests_(state, now) {
  const root = folderId_();
  const folders = {};
  folders[root] = { id: root, name: 'Main folder', path: [], raw: [], checked: [], test: root };
  let level = [root];
  while (level.length) {
    const next = [];
    const items = children_(level);
    items.filter(f => f.mimeType === FOLDER_TYPE && !SETTINGS.IGNORE_FOLDERS.test(f.name.trim())).forEach(f => {
      const parent = folders[f.parents.find(p => folders[p])];
      if (!parent || folders[f.id]) return;
      const node = { id: f.id, name: f.name.trim(), path: parent.path.concat(f.name.trim()), raw: [], checked: [],
                     parent: parent, kids: [] };
      if (parent.isChecked || isChecked_(f.name)) { node.isChecked = true; node.path = parent.path; }
      (parent.kids = parent.kids || []).push(node);
      folders[f.id] = node;
      next.push(f.id);
    });
    items.filter(f => f.mimeType !== FOLDER_TYPE && !SETTINGS.IGNORE_FILES.test(f.name)).forEach(f => {
      const node = folders[f.parents.find(p => folders[p])];
      if (!node) return;
      const file = { key: f.id.slice(-12), name: f.name, created: Date.parse(f.createdTime) };
      if (node.isChecked) node.checked.push(file);
      else if (isChecked_(f.name)) (node.checkedFiles = node.checkedFiles || []).push(file);   // saved beside the scans
      else node.raw.push(file);
    });
    level = next;
  }
  // A Checked folder's files belong to the folder it sits in. One shared Checked folder with a
  // folder per test inside also works: those are matched to the test folder of the same name.
  Object.keys(folders).map(id => folders[id]).filter(n => n.isChecked && n.checked.length).forEach(n => {
    let top = n;
    while (top.parent.isChecked) top = top.parent;
    const home = top.parent;
    const twin = n === top ? null : (home.kids || []).find(k => !k.isChecked && plain_(k.name) === plain_(n.name));
    const target = twin || home;
    target.checkedFiles = (target.checkedFiles || []).concat(n.checked);
  });
  return Object.keys(folders).map(id => folders[id])
    .filter(n => !n.isChecked && (n.raw.length || n.checkedFiles))
    .map(n => testFrom_(n, record_(state, n.id, true), state.start || 0, now))
    .filter(Boolean)
    .sort((a, b) => a.deadline - b.deadline);
}

function plain_(name) {
  return String(name).toLowerCase().replace(/\.[a-z0-9]{2,4}$/, '').replace(/\(\d+\)/g, ' ').replace(/^copy of /, '')
    .replace(/[^\p{L}\p{M}\p{N}]+/gu, ' ').replace(/\b(re)?(checked|evaluated|marked|corrected|graded|report|result|parthu)\b/g, ' ')
    .replace(/\s+/g, ' ').trim();
}

/** Which uploaded copy each checked file is for. Surest matches first: the same file name, the same name
 *  without "(1)" or "checked", the student's name inside a longer one ("Asha Rao" in "XA_Asha_Rao_UT2_checked"),
 *  and last a small spelling difference, only when it can't be anyone else. */
function match_(raw, checked) {
  const done = {}, used = {};
  const pair = (f, c) => { done[f.key] = c; used[c.key] = true; };
  [f => f.name.trim().toLowerCase(), f => plain_(f.name)].forEach(key => {
    const byName = {};
    raw.forEach(f => { if (!done[f.key] && key(f)) (byName[key(f)] = byName[key(f)] || []).push(f); });
    checked.forEach(c => {
      const list = byName[key(c)];
      if (!used[c.key] && list && list.length) pair(list.shift(), c);
    });
  });
  const words = {};
  raw.concat(checked).forEach(f => { words[f.key] = plain_(f.name).split(' ').filter(Boolean); });
  const left = () => raw.filter(f => !done[f.key] && words[f.key].length);
  const free = () => checked.filter(c => !used[c.key]);
  // Longest names first, so "Asha Rao" gets her copy before a plain "Asha" can take it.
  left().sort((a, b) => words[b.key].length - words[a.key].length).forEach(f => {
    const c = free().find(x => (' ' + words[x.key].join(' ') + ' ').includes(' ' + words[f.key].join(' ') + ' '));
    if (c) pair(f, c);
  });
  const near = (f, c) => {
    const a = words[f.key], b = words[c.key];
    if (a.length < 2) return false;
    return b.some((_, i) => i + a.length <= b.length && a.some((w, j) => w === b[i + j]) && a.every((w, j) => close_(w, b[i + j])));
  };
  const rest = left(), spare = free();
  rest.forEach(f => {
    const mine = spare.filter(c => near(f, c));
    if (mine.length === 1 && rest.filter(o => near(o, mine[0])).length === 1) pair(f, mine[0]);
  });
  return { done: done, spare: free() };
}

/** Same word, give or take one letter (words of five letters or more). */
function close_(a, b) {
  if (a === b) return true;
  if (Math.min(a.length, b.length) < 5 || Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (a[i] === b[i]) i++;
  return a.slice(i + 1) === b.slice(i + 1) || a.slice(i) === b.slice(i + 1) || a.slice(i + 1) === b.slice(i);
}

function testFrom_(node, rec, start, now) {
  const since = Math.max(start, rec.since || 0);
  const checkedFiles = node.checkedFiles || [];
  const m = match_(node.raw, checkedFiles);
  const raw = node.raw.filter(f => f.created >= since);
  let copies = raw.map(f => ({ key: f.key, name: f.name, created: f.created, checked: !!m.done[f.key] }));
  let spare = m.spare.filter(f => f.created >= since);
  if (node.raw.length) {
    // Uploaded copies that were moved, not copied, into Checked.
    copies = copies.concat(spare.filter(f => f.key in rec.seen).map(f => ({ key: f.key, name: f.name, created: f.created, checked: true })));
    spare = spare.filter(f => !(f.key in rec.seen));
    if (!copies.length) return null;
  } else {
    copies = spare.map(f => ({ key: f.key, name: f.name, created: f.created, checked: true }));
    spare = [];
  }
  if (!copies.length) return null;
  copies.forEach(c => {
    if (rec.allChecked && c.created <= rec.allChecked) c.checked = true;
    c.sent = rec.sent[c.key] || 0;
    if (c.sent) c.checked = true;
  });
  copies.sort((a, b) => a.name.localeCompare(b.name));
  const unsent = copies.filter(c => !c.sent);
  const first = Math.min.apply(null, (unsent.length ? unsent : copies).map(c => c.created));
  const date = testDate_(node.path, first);
  const t = {
    id: node.id, name: node.path.join(' / ') || node.name, copies: copies, checkedKeys: checkedFiles.map(f => f.key),
    total: copies.length, checked: copies.filter(c => c.checked).length, sent: copies.length - unsent.length,
    extra: rec.allChecked ? 0 : spare.length, uploaded: first, latest: Math.max.apply(null, copies.map(c => c.created)),
    dated: date !== null, hidden: !!rec.hidden, manual: !!rec.allChecked,
    deadline: (date === null ? first : date + SETTINGS.TEST_ENDS_AT_HOUR * HOUR) + SETTINGS.DEADLINE_HOURS * HOUR,
  };
  t.sentAt = unsent.length ? 0 : Math.max.apply(null, copies.map(c => c.sent));
  t.status = !unsent.length ? 'sent' : t.checked === t.total ? 'ready' : 'checking';
  t.late = (t.sentAt || now) > t.deadline;
  t.arrivedLate = first > t.deadline;
  return t;
}

/** The test's date (midnight, India time) from "5 Nov Class 10", "Nov 5", "05-11-2026" or "(7,11,12 Dec)" in the
 *  folder's name or a folder above it. With several dates, the last one before the upload. Null if there's none,
 *  or it's more than 14 days from the upload (a typo). */
function testDate_(path, uploaded) {
  const mon = '(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*', th = '(?:st|nd|rd|th)?';
  const thisYear = new Date(uploaded + IST).getUTCFullYear();
  for (let i = path.length - 1; i >= 0; i--) {
    const s = path[i].toLowerCase(), found = [];
    const add = (days, mo, y) => days.match(/\d+/g).forEach(d => found.push({ d: +d, mo: mo, y: y }));
    for (const m of s.matchAll(new RegExp('\\b((?:\\d{1,2}' + th + '\\s*(?:,|&|and)\\s*)*\\d{1,2})' + th + '[\\s\\-_./]*' + mon + '\\b[\\s\\-_./,]*(20\\d\\d)?', 'g'))) add(m[1], MONTHS.indexOf(m[2]), m[3]);
    if (!found.length) for (const m of s.matchAll(new RegExp('\\b' + mon + '[\\s\\-_./]*(\\d{1,2})' + th + '\\b[\\s\\-_./,]*(20\\d\\d)?', 'g'))) add(m[2], MONTHS.indexOf(m[1]), m[3]);
    if (!found.length && !/\b(ch|chap|chapters?|units?|class|ex|sets?)[\s.]*\d{1,2}[-./]\d/.test(s)) {
      for (const m of s.matchAll(/(?:^|[^\d])(\d{1,2})[-./](\d{1,2})(?:[-./](\d{4}|\d{2}))?(?!\d)/g)) add(m[1], m[2] - 1, m[3] && (m[3].length === 2 ? '20' + m[3] : m[3]));
    }
    const near = [];
    found.filter(f => f.d >= 1 && f.d <= 31 && f.mo >= 0 && f.mo <= 11).forEach(f =>
      (f.y ? [+f.y] : [thisYear - 1, thisYear, thisYear + 1]).map(yr => Date.UTC(yr, f.mo, f.d) - IST)
        .filter(t => uploaded - t < 14 * DAY && t - uploaded < DAY).forEach(t => near.push(t)));
    const before = near.filter(t => t <= uploaded);
    if (near.length) return before.length ? Math.max.apply(null, before) : Math.min.apply(null, near);
  }
  return null;
}

// ------------------------------------------------------------------ reminders

/** Everything worth saying now, as one message, or null. */
function dueMessages_(tests, state, now) {
  const hour = new Date(now + IST).getUTCHours();
  const from = SETTINGS.QUIET_FROM_HOUR, to = SETTINGS.QUIET_TO_HOUR;
  if (from > to ? hour >= from || hour < to : hour >= from && hour < to) return null;
  // A folder still being uploaded to waits until 10 minutes have passed without a new file.
  const open = tests.filter(t => !t.hidden && t.status !== 'sent' &&
    (now - t.latest >= 10 * 60e3 || t.copies.every(c => c.key in record_(state, t.id, true).seen)));
  const today = Math.floor((now + IST) / DAY);
  const events = [];
  open.forEach(t => {
    const rec = record_(state, t.id, true);
    const fresh = t.copies.filter(c => !(c.key in rec.seen));
    let line = '', urgent = false;
    if (fresh.some(c => !c.checked)) line = 'NEW: ' + t.name + ': ' + copies_(fresh.length) + ' uploaded.';
    const soon = now >= t.deadline - SETTINGS.WARN_HOURS_BEFORE * HOUR;
    if (t.late && rec.lateFor !== t.deadline) { urgent = true; line = line || 'LATE: ' + t.name + '.'; }
    else if (!t.late && soon && rec.warnedFor !== t.deadline) { urgent = true; line = line || 'DUE SOON: ' + t.name + '.'; }
    else if (t.status === 'ready' && rec.readyFor !== t.total) line = line || 'CHECKED: ' + t.name + '. Now send them to students.';
    if (line) events.push({ t: t, line: line + ' ' + progress_(t, now), urgent: urgent });
  });
  const summary = open.length && hour >= SETTINGS.DAILY_SUMMARY_HOUR && state.summaryDay !== today;
  if (!events.length && !summary) return null;
  const late = open.filter(t => t.late).length;
  const lines = events.map(e => e.line);
  const rest = open.filter(t => !events.some(e => e.t === t));
  if (rest.length) lines.push('', events.length ? 'Also pending:' : 'Pending:');
  rest.forEach(t => lines.push('- ' + t.name + ': ' + progress_(t, now)));
  const push = events.length ? events.map(e => e.line) : [open.length + ' tests pending, ' + late + ' late.'];
  return {
    subject: events.length === 1 ? events[0].line.split(/\. (?=[A-Z\d])/)[0].replace(/\.$/, '')
      : events.length ? events.length + ' updates on test copies' + (late ? ', ' + late + ' late' : '')
      : 'Pending copies: ' + open.length + (open.length === 1 ? ' test' : ' tests') + (late ? ', ' + late + ' late' : ''),
    lines: lines, push: push, urgent: events.some(e => e.urgent),
    remember: () => {
      events.forEach(e => {
        const rec = record_(state, e.t.id);
        e.t.copies.forEach(c => { rec.seen[c.key] = 1; });
        if (e.t.late) rec.lateFor = e.t.deadline;
        if (now >= e.t.deadline - SETTINGS.WARN_HOURS_BEFORE * HOUR) rec.warnedFor = e.t.deadline;
        if (e.t.status === 'ready') rec.readyFor = e.t.total;
      });
      if (hour >= SETTINGS.DAILY_SUMMARY_HOUR) state.summaryDay = today;
    },
  };
}

function copies_(n) { return n + (n === 1 ? ' copy' : ' copies'); }

function progress_(t, now) {
  const left = Math.floor(Math.abs(t.deadline - now) / HOUR);
  const gap = left < 1 ? 'under an hour' : left < 48 ? left + ' h' : Math.round(left / 24) + ' days';
  return t.checked + ' of ' + t.total + ' checked, ' + t.sent + ' sent. ' +
    (t.late ? 'Was due ' + when_(t.deadline) + ' (' + gap + ' late).' + (t.arrivedLate ? ' The copies were uploaded after that.' : '') : 'Send by ' + when_(t.deadline) + ' (' + gap + ' left).');
}

function send_(subject, lines, urgent, push) {
  const url = PropertiesService.getScriptProperties().getProperty('url');
  MailApp.sendEmail({ to: SETTINGS.MY_EMAIL.trim() || Session.getEffectiveUser().getEmail(), name: 'Copy Tracker',
    subject: (urgent ? '⚠ ' : '') + subject, body: lines.concat(url ? ['', 'Dashboard: ' + url] : []).join('\n') });
  if (!SETTINGS.NTFY_TOPIC.trim()) return;
  try {   // the email already went out: a failed pop-up must not send it again
    UrlFetchApp.fetch('https://ntfy.sh/', { method: 'post', contentType: 'application/json', payload: JSON.stringify({
      topic: SETTINGS.NTFY_TOPIC.trim(), title: subject, message: (push || lines).join('\n').slice(0, 3000), priority: urgent ? 4 : 3, click: url || undefined }) });
  } catch (e) { console.warn('ntfy: ' + e.message); }
}

// ------------------------------------------------------------------ report

/** The report for management: today (days = 1) or the last 7 days, plus everything still pending. */
function report_(all, now, days) {
  const from = (Math.floor((now + IST) / DAY) - days + 1) * DAY - IST;
  const tests = all.filter(t => !t.hidden);
  const sent = tests.filter(t => t.status === 'sent' && t.sentAt >= from);
  const open = tests.filter(t => t.status !== 'sent');
  const arrived = tests.reduce((n, t) => n + t.copies.filter(c => c.created >= from).length, 0);
  const out = tests.reduce((n, t) => n + t.copies.filter(c => c.sent >= from).length, 0);
  const lines = ['*Copy checking report: ' + (days === 1 ? day_(now) : day_(from) + ' to ' + day_(now)) + '*', '',
    'Copies received: ' + arrived, 'Copies sent to students: ' + out,
    'Tests completed: ' + sent.length + (sent.length ? ' (' + sent.filter(t => !t.late).length + ' on time)' : ''),
    'Tests pending: ' + open.length + (open.length ? ' (' + open.filter(t => t.late).length + ' late)' : '')];
  if (sent.length) lines.push('', '*Sent*');
  sent.forEach(t => lines.push('- ' + t.name + ': ' + copies_(t.total) + ', sent ' + when_(t.sentAt) + (t.late ? ' (late, was due ' + when_(t.deadline) + (t.arrivedLate ? '; copies uploaded only on ' + when_(t.uploaded) : '') + ')' : ' (on time)')));
  if (open.length) lines.push('', '*Pending*');
  open.forEach(t => lines.push('- ' + t.name + ': uploaded ' + when_(t.uploaded) + '. ' + progress_(t, now)));
  return lines.join('\n');
}

function when_(ms) {
  const d = new Date(ms + IST), h = d.getUTCHours();
  return day_(ms) + ', ' + (h % 12 || 12) + ':' + ('0' + d.getUTCMinutes()).slice(-2) + (h < 12 ? ' am' : ' pm');
}

function day_(ms) {
  const d = new Date(ms + IST), m = MONTHS[d.getUTCMonth()];
  return d.getUTCDate() + ' ' + m[0].toUpperCase() + m.slice(1);
}

// ------------------------------------------------------------------ memory

/** What's remembered about one test folder. With peek, a folder nobody has touched isn't saved. */
function record_(state, id, peek) {
  const rec = state.tests[id] || { seen: {}, sent: {} };
  if (!peek) state.tests[id] = rec;
  return rec;
}

/** Finished tests leave the list after 45 days; later uploads to the same folder still count. */
function forgetOld_(tests, state, now) {
  tests.filter(t => t.status === 'sent' && now - t.sentAt > 45 * DAY)
    .forEach(t => { state.tests[t.id] = { seen: {}, sent: {}, since: t.latest + 1 }; });
}

/** Loads the memory, runs fn, saves what changed. One at a time, so a click and the timer can't clash. */
function withState_(fn) {
  const lock = LockService.getScriptLock();
  lock.waitLock(60000);
  try {
    const props = PropertiesService.getScriptProperties(), all = props.getProperties();
    let text = '';
    for (let i = 0; i < +(all.parts || 0); i++) text += all['part' + i];
    const state = text ? JSON.parse(text) : { tests: {} };
    const result = fn(state);
    const after = JSON.stringify(state);
    if (after !== text) {
      const parts = after.match(/[^]{1,8000}/g), save = { parts: String(parts.length) };   // a property holds 9 KB
      parts.forEach((p, i) => { save['part' + i] = p; });
      props.setProperties(save);
    }
    return result;
  } finally {
    lock.releaseLock();
  }
}
