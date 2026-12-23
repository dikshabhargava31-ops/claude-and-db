// Runs Code.gs against a pretend Drive: node copies/test.js
const fs = require('fs'), vm = require('vm'), assert = require('assert'), path = require('path');
const code = fs.readFileSync(path.join(__dirname, 'Code.gs'), 'utf8').replace('PASTE_FOLDER_LINK_HERE', 'https://drive.google.com/drive/folders/ROOTROOTROOT?usp=sharing');
const F = 'application/vnd.google-apps.folder';
const at = s => Date.parse(s + '+05:30');

function world(start) {
  const w = { now: at(start), files: [], mail: [], props: {}, failMail: false, n: 0 };
  class FakeDate extends Date { constructor(...a) { super(...(a.length ? a : [w.now])); } static now() { return w.now; } }
  const ctx = { console, Date: FakeDate,
    Drive: { Files: {
      get: () => ({ name: 'Copies', mimeType: F }),
      list: ({ q, pageToken }) => {   // two per page, to exercise paging
        const ids = [...q.matchAll(/'([^']+)' in parents/g)].map(m => m[1]);
        const all = w.files.filter(f => ids.includes(f.parents[0])), i = +(pageToken || 0);
        return { files: all.slice(i, i + 2), nextPageToken: i + 2 < all.length ? String(i + 2) : undefined };
      } } },
    MailApp: { sendEmail: m => { if (w.failMail) throw new Error('quota'); w.mail.push(m); } },
    Session: { getEffectiveUser: () => ({ getEmail: () => 'me@example.com' }) },
    ScriptApp: { getProjectTriggers: () => [], newTrigger: () => ({ timeBased: () => ({ everyMinutes: () => ({ create() {} }) }) }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    PropertiesService: { getScriptProperties: () => ({ getProperties: () => ({ ...w.props }), getProperty: k => w.props[k] || null,
      setProperties: o => { for (const v of Object.values(o)) assert(v.length < 9000); Object.assign(w.props, o); } }) } };
  vm.createContext(ctx); vm.runInContext(code, ctx);
  w.api = ctx;
  w.add = (name, parent, folder) => { const id = ('id' + ++w.n).padStart(20, 'x'); w.files.push({ id, name, parents: [parent || 'ROOTROOTROOT'], mimeType: folder ? F : 'application/pdf', createdTime: new Date(w.now).toISOString() }); return id; };
  w.dir = (name, parent) => w.add(name, parent, true);
  w.go = s => { w.now = at(s); w.mail = []; ctx.checkDrive(); return w.mail; };
  w.get = () => ctx.getDashboard();
  return w;
}

// The normal day: upload, reminder, check, send.
let w = world('2026-12-22T10:00');
const old = w.dir('5 Nov Class 11'); w.add('old.pdf', old); w.files[1].createdTime = '2026-11-06T10:00:00Z';
w.api.setup();
assert.equal(w.mail.length, 1); assert.equal(w.get().tests.length, 0);
w.now = at('2026-12-23T12:00');
const t = w.dir('22 Dec Class 10 science');
['asha.pdf', 'Bina (1).pdf', 'chetan.pdf', 'chetan (1).pdf', 'Question Paper.pdf'].forEach(n => w.add(n, t));
assert.equal(w.go('2026-12-23T12:05').length, 0, 'waits until the upload has finished');
let m = w.go('2026-12-23T12:20');
assert.equal(m.length, 1); assert.match(m[0].subject, /NEW: 22 Dec Class 10 science: 4 copies uploaded/); assert.match(m[0].body, /Send by 23 Dec, 6:00 pm/);
assert.equal(w.go('2026-12-23T12:30').length, 0, 'no repeats');
const ch = w.dir('Checked', t);
w.add('asha_checked.pdf', ch); w.add('bina.pdf', ch); w.add('chetan.pdf', ch);
let d = w.get().tests[0];
assert.deepEqual([d.checked, d.total, d.status, d.waiting.join()], [3, 4, 'checking', 'chetan (1).pdf']);
m = w.go('2026-12-23T18:10'); assert.match(m[0].subject, /⚠ LATE/); assert.match(m[0].body, /3 of 4 checked/);
assert.equal(w.go('2026-12-23T23:00').length, 0, 'quiet at night');
m = w.go('2026-12-24T09:05'); assert.match(m[0].subject, /Pending copies: 1 test, 1 late/);
assert.equal(w.go('2026-12-24T09:15').length, 0);
w.add('chetan (1).pdf', ch);
m = w.go('2026-12-24T10:00'); assert.match(m[0].subject, /CHECKED: 22 Dec Class 10 science/);
w.api.act(t, 'sent'); d = w.get();
assert.equal(d.tests[0].status, 'sent'); assert.equal(d.tests[0].late, true); assert.match(d.reports.today, /4 copies, sent 24 Dec, 10:00 am \(late/);
assert.equal(w.go('2026-12-25T09:05').length, 0, 'nothing pending, no message');
// More copies later in the same folder reopen it.
w.add('new.pdf', t); assert.match(w.go('2026-12-25T09:30')[0].subject, /1 copy uploaded/);
assert.equal(w.get().tests[0].sent, 4);

// Copies moved into Checked; a folder without a date; a failed email is retried.
w = world('2026-12-22T10:00'); w.api.setup();
const ca = w.dir('CA Foundation'); const a = w.add('a.pdf', ca); w.add('b.pdf', ca);
w.failMail = true; assert.throws(() => w.go('2026-12-22T10:30')); w.failMail = false;
m = w.go('2026-12-22T10:40'); assert.match(m[0].subject, /2 copies/); assert.match(m[0].body, /Send by 23 Dec, 10:00 am/);
m = w.go('2026-12-23T04:30'); assert.equal(m.length, 0); m = w.go('2026-12-23T07:00'); assert.match(m[0].subject, /DUE SOON/);
const c2 = w.dir('CHECKED copies', ca); w.files.find(f => f.id === a).parents = [c2];
d = w.get().tests[0]; assert.deepEqual([d.checked, d.total], [1, 2]);
w.api.act(ca, 'sent'); assert.equal(w.get().tests[0].sent, 1);
w.api.act(ca, 'checked'); w.api.act(ca, 'sent'); d = w.get().tests[0]; assert.deepEqual([d.status, d.late], ['sent', false]);
w.api.act(ca, 'unsent'); w.api.act(ca, 'hide'); assert.equal(w.go('2026-12-24T09:30').length, 0);

// One shared Checked folder, and originals deleted after sending.
w = world('2026-12-22T10:00'); w.api.setup();
const s = w.dir('21 Dec Class 12'); const x = w.add('x.pdf', s); const all = w.dir('Checked'); w.add('x.pdf', w.dir('21 Dec Class 12', all));
assert.equal(w.get().tests.length, 1); assert.equal(w.get().tests[0].status, 'ready');
w.api.act(s, 'sent'); w.files = w.files.filter(f => f.id !== x); assert.equal(w.get().tests[0].status, 'sent');
// Memory stays within the property size limit, and finished tests are forgotten without coming back.
for (let i = 0; i < 700; i++) w.add('s' + i + '.pdf', s);
w.go('2026-12-22T11:00'); w.api.act(s, 'checked'); w.api.act(s, 'sent'); assert(+w.props.parts > 1); assert.equal(w.get().tests[0].total, 700);
w.go('2027-02-10T10:00'); w.go('2027-02-10T10:10'); assert.equal(w.get().tests.length, 0);

// Dates in folder names.
const date = (n, up) => { const r = w.api.testDate_([].concat(n), at(up)); return r === null ? null : new Date(r + 5.5 * 36e5).toISOString().slice(0, 10); };
assert.equal(date('4 Nov Class 11', '2026-11-05T15:30'), '2026-11-04');
assert.equal(date('28 Oct Class 11', '2026-10-28T22:00'), '2026-10-28');
assert.equal(date('6 Oct Class 11 ', '2026-11-11T18:47'), null, 'a wrong month is ignored');
assert.equal(date('Dec 31st maths', '2027-01-01T10:00'), '2026-12-31');
assert.equal(date('Class 12 23-12-26', '2026-12-23T19:00'), '2026-12-23');
assert.equal(date('Class 10 Ch 11-12', '2026-12-20T10:00'), null);
assert.equal(date(['22 Dec', 'Class 10'], '2026-12-22T20:00'), '2026-12-22');
assert.equal(date('Foundation batch', '2026-11-11T18:49'), null);
assert(w.api.isChecked_('Checked') && w.api.isChecked_('class10_checked') && !w.api.isChecked_('Unchecked') && !w.api.isChecked_('Not checked'));
assert.equal(date('Class 10 Science 25NOV', '2026-11-26T12:00'), '2026-11-25');
assert.equal(date('Class 10th Maths 17-12-2026 (Basic)', '2026-12-18T15:00'), '2026-12-17');
assert.equal(date('Class X-A - Test 06 - 17 Dec 2026', '2026-12-17T19:00'), '2026-12-17');
assert.equal(date('Iron Test - Day12 (22 Dec)', '2026-12-22T16:00'), '2026-12-22');
assert.equal(date('Law (6 Dec And 7 Dec)', '2026-12-07T19:00'), '2026-12-07');
assert.equal(date('Math,Law (7,11,12 Dec)', '2026-12-07T19:00'), '2026-12-07');
assert.equal(date('Math,Law (7,11,12 Dec)', '2026-12-13T14:00'), '2026-12-12');

// Checked files named the way the checking app names them.
const pairs = (raw, checked) => { const f = n => ({ key: n, name: n }), r = w.api.match_(raw.map(f), checked.map(f)); return raw.map(n => r.done[n] ? r.done[n].name : '-').join() + '|' + r.spare.length; };
assert.equal(pairs(['Asha Rao.pdf', 'Asha.pdf', 'dev (1).pdf'], ['Dev_Nair_ClassX_UT2_17Dec_checked.pdf', 'Asha_Rao_ClassX_UT2_checked.pdf', 'XA_Asha_UT2_checked.pdf']),
  'Asha_Rao_ClassX_UT2_checked.pdf,XA_Asha_UT2_checked.pdf,Dev_Nair_ClassX_UT2_17Dec_checked.pdf|0');
assert.equal(pairs(['Asha.pdf', 'Asha Rao.pdf'], ['Asha_Rao_UT2_checked.pdf']), '-,Asha_Rao_UT2_checked.pdf|0', 'the fuller name wins');
assert.equal(pairs(['Kabeer varma.pdf'], ['Kabeer_Verma_UT2_checked.pdf']), 'Kabeer_Verma_UT2_checked.pdf|0', 'one letter off');
assert.equal(pairs(['Kabeer varma.pdf', 'Kabeer vorma.pdf'], ['Kabeer_Verma_UT2_checked.pdf']), '-,-|1', 'could be either: ask');
assert.equal(pairs(['Aman Jain.pdf'], ['Naman_Jain_UT2_checked.pdf']), '-|1', 'a different student');
assert.equal(pairs(['Rita.pdf'], ['Amrita_UT2_checked.pdf']), '-|1', 'only whole words');

// Folders of finished copies only, things that aren't copies, and folders left out.
w = world('2026-12-22T10:00'); w.api.setup();
const xa = w.dir('Class X-A', w.dir('21 Dec 2026 - Test 09', w.dir('School')));
w.add('XA_Asha_T09_21Dec_checked.pdf', xa);
w.add('IPA_Test09_Class_Score_Sheet.pdf', xa); w.add('Test 09 - Simplified Marks Summary.pdf', w.dir('Result Analysis (Simplified)'));
w.add('Asha_checked.pdf', w.dir('Class 12', w.dir('Teachers Checked copies ')));
const q = w.dir('Accounts (15 Dec)'); ['test paper.pdf', '82221bos66272-p1.pdf', 'Mock 03 – Question Paper.pdf'].forEach(n => w.add(n, q));
assert.deepEqual(w.get().tests.map(x => [x.name, x.status]), [['School / 21 Dec 2026 - Test 09 / Class X-A', 'ready']].map(x => [...x]));
assert.match(w.go('2026-12-22T10:30')[0].subject, /^CHECKED: School/);
// Copies that reached Drive after the deadline: the report says so.
w.add('Asha.pdf', q); w.api.act(xa, 'sent');
assert.match(w.get().reports.today, /Accounts \(15 Dec\).*The copies were uploaded after that/);
w.api.act(q, 'checked'); w.api.act(q, 'sent'); assert.match(w.get().reports.today, /copies uploaded only on 22 Dec/);
console.log('all passed');
