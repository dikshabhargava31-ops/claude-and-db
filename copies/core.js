/* Copy Tracker's rules, shared by the page (index.html) and the workflow (run.js):
 * which copies are checked, sent and due, the report for management, and when a reminder is needed.
 *
 *   scan   what Drive holds, written by the workflow: { readAt, folders: [[id, name, parent index]], files: [[key, name, folder index, created]], seen, told }
 *   marks  what is marked on the page: { folder, start, opened, notify, tests: { folderId: { sent, allChecked, hidden } } }
 */
(function (root) {
'use strict';

const SETTINGS = {
  DEADLINE_HOURS: 24,     // copies must reach students this many hours after the test
  TEST_ENDS_AT_HOUR: 18,  // the clock starts at this hour on the test date in the folder's name (18 = 6 pm)

  REMIND_HOURS_BEFORE: 6,         // a reminder this long before the deadline, if copies are still unsent
  REMIND_FROM: 9, REMIND_TO: 21,  // no reminders outside these hours (India time)

  // Files that aren't students' copies.
  IGNORE_FILES: /(question|test|sample)[\s_-]*paper|answer[\s_-]*key|marking[\s_-]*scheme|model[\s_-]*answer|solution|(marks|score|result)[\s_-]*(summary|sheet)|result[\s_-]*analysis|^qp\b|^\d+bos\d+/i,
  // Folders to leave out completely, with everything inside them.
  IGNORE_FOLDERS: /^teachers?\b.*\bchecked\b|result[\s_-]*analysis/i,
};

const HOUR = 3600e3, DAY = 24 * HOUR, IST = 5.5 * HOUR;
const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];

/** The folder id in a Drive link (or the id itself); '' if there's none. */
function folderId_(text) {
  const s = String(text || '').trim(), m = s.match(/folders\/([\w-]{10,})/) || s.match(/[?&]id=([\w-]{10,})/);
  const id = m ? m[1] : s;
  return /^[\w-]{10,}$/.test(id) ? id : '';
}

/** For folders ("Checked Copies") and for files ("Asha_Rao_UT2_checked.pdf"). */
function isChecked_(name) {
  return /\bchecked\b/i.test(name.replace(/_/g, ' ')) && !/\b(un|not|to be)[\s-]*checked\b/i.test(name.replace(/_/g, ' '));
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

/** One entry per folder that holds copies, with what's checked, sent and due. */
function readTests(scan, marks, now) {
  const nodes = [];
  (scan.folders || []).forEach(([id, name, up], i) => {
    const parent = up < 0 ? null : nodes[up];
    const node = { id: id, name: parent ? name.trim() : 'Main folder', path: parent ? parent.path.concat(name.trim()) : [], raw: [], checked: [], kids: [], parent: parent };
    if (parent && (parent.isChecked || isChecked_(name))) { node.isChecked = true; node.path = parent.path; }
    if (parent) parent.kids.push(node);
    nodes[i] = node;
  });
  (scan.files || []).forEach(([key, name, up, created]) => {
    const node = nodes[up], file = { key: key, name: name, created: created };
    if (node.isChecked) node.checked.push(file);
    else if (isChecked_(name)) (node.checkedFiles = node.checkedFiles || []).push(file);   // saved beside the scans
    else node.raw.push(file);
  });
  // A Checked folder's files belong to the folder it sits in. One shared Checked folder with a
  // folder per test inside also works: those are matched to the test folder of the same name.
  nodes.filter(n => n.isChecked && n.checked.length).forEach(n => {
    let top = n;
    while (top.parent.isChecked) top = top.parent;
    const home = top.parent;
    const twin = n === top ? null : home.kids.find(k => !k.isChecked && plain_(k.name) === plain_(n.name));
    const target = twin || home;
    target.checkedFiles = (target.checkedFiles || []).concat(n.checked);
  });
  return nodes.filter(n => !n.isChecked && (n.raw.length || n.checkedFiles))
    .map(n => testFrom_(n, Object.assign({ sent: {} }, (marks.tests || {})[n.id], { seen: (scan.seen || {})[n.id] || {} }), marks.start || 0, now))
    .filter(t => t && !old_(t, now))
    .sort((a, b) => a.deadline - b.deadline);
}

/** Finished tests leave the list after 45 days. */
function old_(t, now) { return t.status === 'sent' && now - t.sentAt > 45 * DAY; }

/** Changes marks. action: sent, unsent, checked, unchecked, hide, show */
function act(scan, marks, testId, action, now) {
  const test = readTests(scan, marks, now).find(t => t.id === testId);
  if (!test) throw new Error('That folder is no longer in Drive.');
  marks.tests = marks.tests || {};
  const rec = marks.tests[testId] = Object.assign({ sent: {} }, marks.tests[testId]);
  if (action === 'sent') {
    test.copies.filter(c => c.checked && !c.sent).forEach(c => { rec.sent[c.key] = now; });
    test.checkedKeys.forEach(k => { if (!rec.sent[k]) rec.sent[k] = now; });
  } else if (action === 'unsent') rec.sent = {};
  else if (action === 'checked') rec.allChecked = now;
  else if (action === 'unchecked') delete rec.allChecked;
  else if (action === 'hide') rec.hidden = true;
  else if (action === 'show') delete rec.hidden;
  else throw new Error('Unknown action');
  return marks;
}

/** Remembers the copies seen, so one later moved into Checked is still recognised. */
function remember(scan, marks, now) {
  scan.seen = scan.seen || {};
  readTests(scan, marks, now).forEach(t => t.copies.forEach(c => { (scan.seen[t.id] = scan.seen[t.id] || {})[c.key] = 1; }));
}

function testFrom_(node, rec, start, now) {
  const since = start;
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

// ------------------------------------------------------------------ report

function copies_(n) { return n + (n === 1 ? ' copy' : ' copies'); }

function progress_(t, now) {
  const left = Math.floor(Math.abs(t.deadline - now) / HOUR);
  const gap = left < 1 ? 'under an hour' : left < 48 ? left + ' h' : Math.round(left / 24) + ' days';
  return t.checked + ' of ' + t.total + ' checked, ' + t.sent + ' sent. ' +
    (t.late ? 'Was due ' + when_(t.deadline) + ' (' + gap + ' late).' + (t.arrivedLate ? ' The copies were uploaded after that.' : '') : 'Send by ' + when_(t.deadline) + ' (' + gap + ' left).');
}

/** The report for management: today (days = 1) or the last 7 days, plus everything still pending. */
function report(all, now, days) {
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

// ------------------------------------------------------------------ reminders

/** The reminder due now, or null: copies uploaded since the page was last opened, a deadline that is near,
 *  or a test that is late (once a day). It names test folders, never students. */
function reminder(tests, marks, told, now) {
  const hour = new Date(now + IST).getUTCHours();
  if (marks.notify === false || hour < SETTINGS.REMIND_FROM || hour >= SETTINGS.REMIND_TO) return null;
  const keys = [], late = [], soon = [], fresh = [];
  const add = (list, key, t) => { if (!told[key]) { keys.push(key); list.push('- ' + t.name + ': ' + progress_(t, now)); } };
  tests.filter(t => !t.hidden && t.status !== 'sent').forEach(t => {
    if (t.late) add(late, 'late:' + t.id + ':' + day_(now), t);
    else if (t.deadline - now <= SETTINGS.REMIND_HOURS_BEFORE * HOUR) add(soon, 'soon:' + t.id + ':' + t.deadline, t);
    else if (t.latest > (marks.opened || 0) && now - t.latest >= HOUR / 2) add(fresh, 'new:' + t.id + ':' + t.latest, t);
  });
  if (!keys.length) return null;
  const n = (list, what) => list.length ? list.length + ' ' + what : '';
  const part = (title, list) => list.length ? ['*' + title + '*'].concat(list, '') : [];
  return {
    keys: keys,
    title: 'Copies: ' + [n(late, 'late'), n(soon, 'due soon'), n(fresh, 'new')].filter(Boolean).join(', '),
    text: part('Late', late).concat(part('Due soon', soon), part('New copies uploaded', fresh)).join('\n').trim(),
  };
}

const api = { SETTINGS, HOUR, DAY, IST, folderId: folderId_, isChecked: isChecked_, match: match_, testDate: testDate_, readTests, act, remember, report, reminder, when: when_, day: day_ };
if (typeof module !== 'undefined') module.exports = api; else root.Copies = api;
})(this);
