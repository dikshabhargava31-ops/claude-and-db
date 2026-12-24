// Checks the rules and the checker against a pretend Drive: node copies/test.js
const assert = require('assert');
const C = require('./core.js'), run = require('./run.js');
const F = 'application/vnd.google-apps.folder', ROOT = 'ROOTROOTROOT';
const at = s => Date.parse(s + '+05:30');
const RealDate = Date;
let clock = 0;
global.Date = class extends RealDate { constructor(...a) { super(...(a.length ? a : [clock])); } static now() { return clock; } };
console.log = (log => (...a) => { if (a[0] === 'all passed') log(...a); })(console.log);

/** A pretend Drive, saved files and outbox. w.get(time) runs one check, as the workflow does, and lists the tests. */
function world(start) {
  clock = at(start);
  const w = { files: [], n: 0, mail: [], marks: { folder: ROOT, start: clock - 2 * C.DAY, tests: {} }, scan: {}, sha: 0, saves: 0 };
  w.io = {
    load: async () => ({ marks: w.marks, scan: JSON.parse(JSON.stringify(w.scan)), sha: w.sha }),
    save: async (scan, sha) => { if (sha !== w.sha || w.clash-- > 0) throw Object.assign(new Error('409'), { status: 409 }); w.scan = JSON.parse(JSON.stringify(scan)); w.sha++; w.saves++; },
    readDrive: root => { if (w.broken) throw new run.DriveError('share it'); return run.readDrive(root, async id => w.files.filter(f => f.parent === id)); },
    send: (title, text) => { if (w.failMail) return false; w.mail.push(title + '\n' + text); return true; },
    robot: () => 'robot@example.com',
  };
  w.add = (name, parent, folder) => { const id = ('id' + ++w.n).padStart(20, 'x'); w.files.push({ id, name, parent: parent || ROOT, mimeType: folder ? F : 'application/pdf', createdTime: new Date(clock).toISOString() }); return id; };
  w.dir = (name, parent) => w.add(name, parent, true);
  w.list = () => C.readTests(w.scan, w.marks, clock).map(t => Object.assign(t, { due: C.when(t.deadline), waiting: t.copies.filter(c => !c.checked).map(c => c.name) }));
  w.get = async s => { if (s) clock = at(s); await run.check({ io: w.io }); return w.list(); };
  w.go = async s => { clock = at(s); w.mail = []; await run.check({ io: w.io, remind: true }); return w.mail; };
  w.act = (id, what) => C.act(w.scan, w.marks, id, what, clock);
  w.today = () => C.report(w.list(), clock, 1);
  return w;
}

(async () => {
// The normal day: upload, check, send.
let w = world('2026-12-22T10:00');
const old = w.dir('5 Nov Class 11'); w.add('old.pdf', old); w.files[1].createdTime = '2026-11-06T10:00:00Z';
assert.equal((await w.get()).length, 0, 'work from before the first use is left out');
clock = at('2026-12-23T12:00');
const t = w.dir('22 Dec Class 10 science');
['asha.pdf', 'Bina (1).pdf', 'chetan.pdf', 'chetan (1).pdf', 'Question Paper.pdf'].forEach(n => w.add(n, t));
let d = (await w.get('2026-12-23T12:20'))[0];
assert.deepEqual([d.total, d.late, d.due], [4, false, '23 Dec, 6:00 pm']);
const ch = w.dir('Checked', t);
w.add('asha_checked.pdf', ch); w.add('bina.pdf', ch); w.add('chetan.pdf', ch);
d = (await w.get('2026-12-23T18:10'))[0];
assert.deepEqual([d.checked, d.total, d.status, d.late, d.waiting.join()], [3, 4, 'checking', true, 'chetan (1).pdf']);
w.add('chetan (1).pdf', ch); assert.equal((await w.get('2026-12-24T10:00'))[0].status, 'ready');
w.act(t, 'sent'); d = (await w.get())[0];
assert.equal(d.status, 'sent'); assert.equal(d.late, true); assert.match(w.today(), /• 22 Dec Class 10 science: 4 copies, late \(sent 24 Dec\)/);
// More copies later in the same folder reopen it.
w.add('new.pdf', t); d = (await w.get('2026-12-25T09:30'))[0]; assert.deepEqual([d.status, d.sent, d.total], ['checking', 4, 5]);

// Copies moved into Checked; a folder without a date; marking by hand.
w = world('2026-12-22T10:00');
const ca = w.dir('CA Foundation'); const a = w.add('a.pdf', ca); w.add('b.pdf', ca);
assert.equal((await w.get('2026-12-22T10:40'))[0].due, '23 Dec, 10:00 am');
const c2 = w.dir('CHECKED copies', ca); w.files.find(f => f.id === a).parent = c2;
d = (await w.get('2026-12-23T07:00'))[0]; assert.deepEqual([d.checked, d.total], [1, 2]);
w.act(ca, 'sent'); assert.equal((await w.get())[0].sent, 1);
w.act(ca, 'checked'); w.act(ca, 'sent'); d = (await w.get())[0]; assert.deepEqual([d.status, d.late], ['sent', false]);
w.act(ca, 'unsent'); w.act(ca, 'hide'); assert.equal((await w.get())[0].hidden, true);

// One shared Checked folder, and originals deleted after sending.
w = world('2026-12-22T10:00');
const s = w.dir('21 Dec Class 12'); const x = w.add('x.pdf', s); const all = w.dir('Checked'); w.add('x.pdf', w.dir('21 Dec Class 12', all));
assert.equal((await w.get()).length, 1); assert.equal((await w.get())[0].status, 'ready');
w.act(s, 'sent'); w.files = w.files.filter(f => f.id !== x); assert.equal((await w.get())[0].status, 'sent');
// Finished tests leave the list after 45 days without coming back.
for (let i = 0; i < 700; i++) w.add('s' + i + '.pdf', s);
await w.get('2026-12-22T11:00'); w.act(s, 'checked'); w.act(s, 'sent'); assert.equal((await w.get())[0].total, 701);
await w.get('2027-02-10T10:00'); assert.equal((await w.get('2027-02-10T10:10')).length, 0);

// Dates in folder names.
const date = (n, up) => { const r = C.testDate([].concat(n), at(up)); return r === null ? null : new Date(r + 5.5 * 36e5).toISOString().slice(0, 10); };
assert.equal(date('4 Nov Class 11', '2026-11-05T15:30'), '2026-11-04');
assert.equal(date('28 Oct Class 11', '2026-10-28T22:00'), '2026-10-28');
assert.equal(date('6 Oct Class 11 ', '2026-11-11T18:47'), null, 'a wrong month is ignored');
assert.equal(date('Dec 31st maths', '2027-01-01T10:00'), '2026-12-31');
assert.equal(date('Class 12 23-12-26', '2026-12-23T19:00'), '2026-12-23');
assert.equal(date('Class 10 Ch 11-12', '2026-12-20T10:00'), null);
assert.equal(date(['22 Dec', 'Class 10'], '2026-12-22T20:00'), '2026-12-22');
assert.equal(date('Foundation batch', '2026-11-11T18:49'), null);
assert(C.isChecked('Checked') && C.isChecked('class10_checked') && !C.isChecked('Unchecked') && !C.isChecked('Not checked'));
assert.equal(date('Class 10 Science 25NOV', '2026-11-26T12:00'), '2026-11-25');
assert.equal(date('Class 10th Maths 17-12-2026 (Basic)', '2026-12-18T15:00'), '2026-12-17');
assert.equal(date('Class X-A - Test 06 - 17 Dec 2026', '2026-12-17T19:00'), '2026-12-17');
assert.equal(date('Iron Test - Day12 (22 Dec)', '2026-12-22T16:00'), '2026-12-22');
assert.equal(date('Law (6 Dec And 7 Dec)', '2026-12-07T19:00'), '2026-12-07');
assert.equal(date('Math,Law (7,11,12 Dec)', '2026-12-07T19:00'), '2026-12-07');
assert.equal(date('Math,Law (7,11,12 Dec)', '2026-12-13T14:00'), '2026-12-12');

// Checked files named the way the checking app names them.
const pairs = (raw, checked) => { const f = n => ({ key: n, name: n }), r = C.match(raw.map(f), checked.map(f)); return raw.map(n => r.done[n] ? r.done[n].name : '-').join() + '|' + r.spare.length; };
assert.equal(pairs(['Asha Rao.pdf', 'Asha.pdf', 'dev (1).pdf'], ['Dev_Nair_ClassX_UT2_17Dec_checked.pdf', 'Asha_Rao_ClassX_UT2_checked.pdf', 'XA_Asha_UT2_checked.pdf']),
  'Asha_Rao_ClassX_UT2_checked.pdf,XA_Asha_UT2_checked.pdf,Dev_Nair_ClassX_UT2_17Dec_checked.pdf|0');
assert.equal(pairs(['Asha.pdf', 'Asha Rao.pdf'], ['Asha_Rao_UT2_checked.pdf']), '-,Asha_Rao_UT2_checked.pdf|0', 'the fuller name wins');
assert.equal(pairs(['Kabeer varma.pdf'], ['Kabeer_Verma_UT2_checked.pdf']), 'Kabeer_Verma_UT2_checked.pdf|0', 'one letter off');
assert.equal(pairs(['Kabeer varma.pdf', 'Kabeer vorma.pdf'], ['Kabeer_Verma_UT2_checked.pdf']), '-,-|1', 'could be either: ask');
assert.equal(pairs(['Aman Jain.pdf'], ['Naman_Jain_UT2_checked.pdf']), '-|1', 'a different student');
assert.equal(pairs(['Rita.pdf'], ['Amrita_UT2_checked.pdf']), '-|1', 'only whole words');

// Folders of finished copies only, things that aren't copies, and folders left out.
w = world('2026-12-22T10:00');
const xa = w.dir('Class X-A', w.dir('21 Dec 2026 - Test 09', w.dir('School')));
w.add('XA_Asha_T09_21Dec_checked.pdf', xa);
w.add('IPA_Test09_Class_Score_Sheet.pdf', xa); w.add('Test 09 - Simplified Marks Summary.pdf', w.dir('Result Analysis (Simplified)'));
w.add('Asha_checked.pdf', w.dir('Class 12', w.dir('Teachers Checked copies ')));
const q = w.dir('Accounts (15 Dec)'); ['test paper.pdf', '82221bos66272-p1.pdf', 'Mock 03 – Question Paper.pdf'].forEach(n => w.add(n, q));
assert.deepEqual((await w.get()).map(x => [x.name, x.status]), [['School · 21 Dec 2026 - Test 09 · Class X-A', 'ready']].map(x => [...x]));
// Copies that reached Drive after the deadline: the report says so.
w.add('Asha.pdf', q); w.act(xa, 'sent');
assert.match((await w.get(), w.today()), /Accounts \(15 Dec\): 1 copy to check \(due 16 Dec, but uploaded only on 22 Dec\)/);
w.act(q, 'checked'); w.act(q, 'sent'); assert.match((await w.get(), w.today()), /late \(uploaded late, on 22 Dec\)/);

// Reminders: new copies when the page hasn't been opened since, 6 hours before the deadline, then once a day while late.
w = world('2026-12-22T11:00');
const r1 = w.dir('22 Dec Class 10'); w.add('Asha.pdf', r1);
assert.equal((await w.go('2026-12-22T11:10')).length, 0, 'the upload may still be going on');
let m = await w.go('2026-12-22T11:45');
assert.equal(m[0], 'Test copies: 1 new\n📄 NEW COPIES\n\n22 Dec Class 10\n1 copy to check. Send by tomorrow, 6 pm');
assert(!/Asha/.test(m[0]), 'no student names in messages');
assert.equal((await w.go('2026-12-22T12:00')).length, 0, 'only once');
clock = at('2026-12-22T14:00'); w.add('Bina.pdf', r1); w.marks.opened = at('2026-12-22T14:20');
assert.equal((await w.go('2026-12-22T15:00')).length, 0, 'the page was opened after the upload');
assert.match((await w.go('2026-12-23T12:10'))[0], /^Test copies: 1 due soon\n⏰ DUE SOON\n\n22 Dec Class 10\n2 copies to check\. Send by today, 6 pm$/);
assert.match((await w.go('2026-12-23T18:05'))[0], /^Test copies: 1 late\n🔴 LATE\n\n22 Dec Class 10\n2 copies to check$/);
assert.equal((await w.go('2026-12-24T07:00')).length, 0, 'quiet before 9 am');
assert.equal((await w.go('2026-12-24T09:05')).length, 1); assert.equal((await w.go('2026-12-24T15:00')).length, 0);
w.marks.notify = false; assert.equal((await w.go('2026-12-25T09:05')).length, 0); w.marks.notify = true;
w.failMail = true; await w.go('2026-12-25T10:00'); w.failMail = false; assert.equal((await w.go('2026-12-25T10:15')).length, 1, 'tried again after a failed send');
w.act(r1, 'checked'); w.act(r1, 'sent'); assert.equal((await w.go('2026-12-26T09:05')).length, 0, 'sent: no more reminders');

// Finished outside the tracker: one click. A long list stays short.
w = world('2026-12-22T11:00');
for (let i = 1; i <= 7; i++) w.add('Asha.pdf', w.dir('Test ' + i, i === 1 ? w.dir('Class 10') : ROOT));
m = await w.go('2026-12-23T12:00'); assert.match(m[0], /^Test copies: 7 late/); assert.match(m[0], /and 2 more$/);
const one = w.list().find(x => x.title === 'Test 1'); assert.deepEqual([one.name, one.within], ['Class 10 · Test 1', 'Class 10']);
w.act(one.id, 'done'); assert.deepEqual(w.list().filter(x => x.status === 'sent').map(x => x.title), ['Test 1']);

// One new copy in an older folder: every copy in it counts, not just the new one.
w = world('2026-12-24T00:04'); clock = at('2026-12-21T18:04'); const mt = w.dir('Class XII Maths 18-12-2026');
for (let i = 0; i < 7; i++) w.add('s' + i + '.pdf', mt);
assert.equal((await w.get('2026-12-22T10:00')).length, 0, 'all old: left out');
clock = at('2026-12-22T12:48'); const nw = w.add('s7.pdf', mt); assert.equal((await w.get('2026-12-24T00:10'))[0].total, 8);
w.marks.tests[mt] = { sent: { [nw.slice(-12)]: clock } };   // marked as sent when only one copy was showing
assert.deepEqual(w.list().map(x => [x.status, x.sent]), [['sent', 8]]);
clock += C.HOUR; w.add('s8.pdf', mt); await w.get(); assert.deepEqual(w.list().map(x => [x.status, x.sent, x.total]), [['checking', 8, 9]]);
w.act(mt, 'checked'); assert.equal(w.list()[0].sent, 8); w.act(mt, 'unsent'); assert.equal(w.list()[0].sent, 0);

// The checker: saves only when needed, retries when someone else saved, and keeps the old list if Drive fails.
w = world('2026-12-26T09:00'); const r2 = w.dir('26 Dec Class 10'); w.add('Asha.pdf', r2); w.add('Bina.pdf', r2); await w.get();
w.saves = 0; await w.get('2026-12-26T09:20'); assert.equal(w.saves, 0); await w.get('2026-12-26T10:30'); assert.equal(w.saves, 1);
w.add('Late.pdf', r2); w.clash = 2; assert.equal((await w.get())[0].total, 3); w.clash = 0;
w.broken = true; assert.equal((await w.get())[0].total, 3); assert.equal(w.scan.error, 'share it');
w.broken = false; await w.get(); assert.equal(w.scan.error, '');
w.marks = {}; assert.equal(await run.check({ io: w.io }), false, 'no folder chosen yet');
assert.equal(C.folderId('https://drive.google.com/drive/folders/ROOTROOTROOT?usp=sharing'), ROOT); assert.equal(C.folderId('hello'), '');
// Choosing an earlier start date brings in older tests; tests already marked as sent stay sent.
w = world('2026-12-24T10:00'); clock = at('2026-12-06T12:00');
const o1 = w.dir('CAFC Accounting (6 Dec)', w.dir('CA Foundation')); w.add('Asha.pdf', o1); w.add('Bina.pdf', o1); const o2 = w.dir('Maths 5 Dec'); w.add('Asha.pdf', o2);
clock = at('2026-12-23T10:00'); const late2 = w.add('Bina.pdf', o2); w.marks.tests[o2] = { sent: { [late2.slice(-12)]: clock } };
await w.get('2026-12-24T10:00'); assert.deepEqual(w.list().map(x => [x.status, x.sent]), [['sent', 2]]);
assert.deepEqual(C.older(w.scan, w.marks, clock).map(x => [x.group, x.total]), [['CA Foundation', 2]]);
C.startFrom(w.marks, '2026-12-06'); assert.deepEqual(w.list().map(x => [x.status, x.sent]).sort(), [['checking', 0], ['sent', 2]]); assert.equal(C.older(w.scan, w.marks, clock).length, 0);

// Scans in "Unchecked Scanned Copies" belong to the test beside its Checked folder; question papers aren't copies.
w = world('2026-12-22T10:00'); const uc = w.dir('Accounts (21 Dec)'); w.add('Asha.pdf', w.dir('Unchecked Scanned Copies', uc)); w.add('Asha_T1_checked.pdf', w.dir('Checked Copies', uc)); w.add('x.pdf', w.dir('Question Paper', uc));
['19 Dec – Major Test 3 – Question (A4 Print).pdf', 'Test_10_7_Dec_2026.pdf', 'Physics_Test_B-PHY-17_4_Dec_2026.pdf', 'Test 08 Bus. Studies Paper 16-12-2026.pdf'].forEach(n => w.add(n, uc));
assert.deepEqual((await w.get()).map(x => [x.name, x.status, x.total]), [['Accounts (21 Dec)', 'ready', 1]]);
assert(!C.SETTINGS.IGNORE_FILES.test('Asha_Rao_SST_Eco_Test06_checked.pdf'));

// The page asks for core.js by its contents, so a browser never pairs the page with an older core.js it has stored.
const hash = require('crypto').createHash('sha256').update(require('fs').readFileSync(__dirname + '/core.js')).digest('hex').slice(0, 8);
assert(require('fs').readFileSync(__dirname + '/index.html', 'utf8').includes('core.js?v=' + hash), 'core.js changed: put ?v=' + hash + ' in index.html');
console.log('all passed');
})().catch(e => { console.error(e); process.exit(1); });
