// One call(name, args) for the page. "server" talks to server.js; "demo" keeps everything in this browser.
import { run, newId } from './shop.js';
import { UserError } from './catalog.js';

const meta = document.querySelector('meta[name=backend]');
export const isDemo = meta.content !== 'server';
export const testPayments = isDemo || meta.dataset.testPayments === '1';

async function remote(name, args) {
  let r;
  try { r = await fetch('/api/' + name, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(args) }); }
  catch { throw new UserError('No connection. Check your internet and try again.'); }
  const out = await r.json().catch(() => ({ error: 'Something went wrong. Please try again.' }));
  if (!r.ok) throw new UserError(out.error);
  return out;
}

const KEY = 'guldasta-demo-1';
let memory = null;
const load = () => { try { memory = JSON.parse(localStorage.getItem(KEY)) || memory; } catch { /* private mode: stay in memory */ } return memory || { me: null, rows: {} }; };
const save = d => { memory = d; try { localStorage.setItem(KEY, JSON.stringify(d)); } catch { /* same */ } };
const storeFor = d => ({
  get: (k, id) => structuredClone(d.rows[k + '/' + id] || null),
  put: (k, row) => { d.rows[k + '/' + row.id] = structuredClone(row); },
  list: (k, owner) => Object.entries(d.rows).filter(([key, r]) => key.startsWith(k + '/') && r.owner === owner).map(([, r]) => structuredClone(r)).reverse(),
  tx: fn => fn(),
});
async function local(name, args) {
  const d = load();                                             // a failed action never reaches save()
  let out = {};
  if (name === 'signup') {
    const who = String(args.name || '').trim().slice(0, 40);
    if (!who) throw new UserError('Enter your name.');
    let u = Object.entries(d.rows).find(([k, r]) => k.startsWith('user/') && r.name.toLowerCase() === who.toLowerCase())?.[1];
    if (!u) { u = { id: newId(), name: who, tokens: 0 }; d.rows['user/' + u.id] = u; }
    d.me = u.id;
  } else if (name === 'logout') d.me = null;
  else out = run(storeFor(d), d.me, name, args, { testPayments: true });
  save(d);
  return out;
}
export const call = (name, args = {}) => (isDemo ? local : remote)(name, args);
export const demoPeople = () => Object.entries(load().rows).filter(([k]) => k.startsWith('user/')).map(([, r]) => r.name);
