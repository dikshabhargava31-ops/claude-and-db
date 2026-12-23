#!/usr/bin/env node
/* Tests the Parthu Connect key (PARTHU_CONNECT_KEY) with read-only requests. This repository's run logs are
 * public: it prints status codes and field names only, never values, names or the key. */
'use strict';
const key = (process.env.PARTHU_CONNECT_KEY || '').trim();
const fields = v => Array.isArray(v) ? 'list of ' + (v.length ? fields(v[0]) : 'nothing') : v && typeof v === 'object'
  ? '{' + Object.keys(v).filter(k => /^[a-z][A-Za-z_]{0,24}$/.test(k)).slice(0, 25).join(', ') + '}' : typeof v;
(async () => {
  console.log(key ? 'The key is set.' : 'PARTHU_CONNECT_KEY is missing.');
  if (!key) process.exit(1);
  const ways = { 'Authorization: Bearer': { Authorization: 'Bearer ' + key }, 'x-api-key': { 'x-api-key': key } };
  for (const [way, headers] of Object.entries(ways)) for (const path of ['/api/me', '/api/templates']) {
    try {
      const r = await fetch('https://connect.parthuai.com' + path, { headers, redirect: 'manual', signal: AbortSignal.timeout(15000) });
      const body = await r.json().catch(() => null);
      console.log(`${way} ${path}: ${r.status} ${r.ok ? fields(body) : ''}`);
    } catch (e) { console.log(`${way} ${path}: no answer (${e.name})`); }
  }
})();
