// Guldasta server. No dependencies: Node's own HTTP server, crypto and SQLite.
import http from 'node:http';
import { readFile, mkdir } from 'node:fs/promises';
import { DatabaseSync } from 'node:sqlite';
import { randomBytes, scrypt, timingSafeEqual, createHash } from 'node:crypto';
import { promisify } from 'node:util';
import path from 'node:path';
import { run, newId } from './public/shop.js';
import { UserError } from './public/catalog.js';

const ROOT = path.join(import.meta.dirname, 'public');
const kdf = promisify(scrypt);
const sha = v => createHash('sha256').update(v).digest('hex');
const SESSION_DAYS = 30;

export function sqliteStore(file) {
  const db = new DatabaseSync(file);
  db.exec(`PRAGMA journal_mode=WAL; PRAGMA busy_timeout=4000;
    CREATE TABLE IF NOT EXISTS docs(kind TEXT, id TEXT, owner TEXT, body TEXT NOT NULL, PRIMARY KEY(kind,id));
    CREATE INDEX IF NOT EXISTS docs_owner ON docs(kind,owner);
    CREATE TABLE IF NOT EXISTS logins(email TEXT PRIMARY KEY, user TEXT NOT NULL, salt BLOB NOT NULL, hash BLOB NOT NULL);
    CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, user TEXT NOT NULL, expires INTEGER NOT NULL);`);
  const get = db.prepare('SELECT body FROM docs WHERE kind=? AND id=?');
  const put = db.prepare('INSERT INTO docs VALUES(?,?,?,?) ON CONFLICT(kind,id) DO UPDATE SET owner=excluded.owner, body=excluded.body');
  const list = db.prepare('SELECT body FROM docs WHERE kind=? AND owner=? ORDER BY rowid DESC');
  return {
    db,
    get: (k, id) => { const r = get.get(k, id); return r ? JSON.parse(r.body) : null; },
    put: (k, row) => { put.run(k, row.id, row.owner ?? null, JSON.stringify(row)); },
    list: (k, owner) => list.all(k, owner).map(r => JSON.parse(r.body)),
    tx(fn) {
      db.exec('BEGIN IMMEDIATE');
      try { const r = fn(); db.exec('COMMIT'); return r; } catch (e) { db.exec('ROLLBACK'); throw e; }
    },
  };
}

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml' };
const CSP = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; frame-ancestors 'none'; base-uri 'none'";

export function createApp({ store, testPayments = false, secureCookies = false }) {
  const { db } = store;
  const q = {
    login: db.prepare('SELECT * FROM logins WHERE email=?'),
    addLogin: db.prepare('INSERT INTO logins VALUES(?,?,?,?)'),
    session: db.prepare('SELECT user FROM sessions WHERE id=? AND expires>?'),
    addSession: db.prepare('INSERT INTO sessions VALUES(?,?,?)'),
    dropSession: db.prepare('DELETE FROM sessions WHERE id=? OR expires<?'),
  };

  // Limits guesses at passwords and gift codes. Kept in memory, per address.
  const hits = new Map();
  const limit = (key, max) => {
    const now = Date.now();
    if (hits.size > 10000) for (const [k, v] of hits) if (v.until < now) hits.delete(k);
    let h = hits.get(key);
    if (!h || h.until < now) hits.set(key, h = { n: 0, until: now + 10 * 60e3 });
    if (++h.n > max) throw new UserError('Too many tries. Please wait ten minutes.');
  };

  const cookie = (v, age) => `sid=${v}; HttpOnly; SameSite=Lax; Path=/; Max-Age=${age}${secureCookies ? '; Secure' : ''}`;
  const startSession = (res, user) => {
    const sid = randomBytes(32).toString('base64url');
    q.addSession.run(sha(sid), user, Date.now() + SESSION_DAYS * 864e5);
    res.setHeader('Set-Cookie', cookie(sid, SESSION_DAYS * 86400));
  };

  const auth = {
    async signup(req, res, a) {
      const email = String(a.email || '').trim().toLowerCase(), name = String(a.name || '').trim().slice(0, 40), pw = String(a.password || '');
      if (!name) throw new UserError('Enter your name.');
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || email.length > 200) throw new UserError('Enter a valid email address.');
      if (pw.length < 8 || pw.length > 200) throw new UserError('Use a password of at least 8 characters.');
      const salt = randomBytes(16), hash = await kdf(pw, salt, 64), id = newId();
      store.tx(() => {
        if (q.login.get(email)) throw new UserError('This email already has an account. Sign in instead.');
        q.addLogin.run(email, id, salt, hash);
        store.put('user', { id, name, tokens: 0 });
      });
      startSession(res, id);
      return {};
    },
    async login(req, res, a) {
      const email = String(a.email || '').trim().toLowerCase();
      limit('mail ' + email, 10);
      const row = q.login.get(email);
      const hash = await kdf(String(a.password || '').slice(0, 200), row ? row.salt : Buffer.alloc(16), 64);
      if (!row || !timingSafeEqual(hash, Buffer.from(row.hash))) throw new UserError('Email or password is wrong.');
      startSession(res, row.user);
      return {};
    },
    async logout(req, res, a, sid) {
      q.dropSession.run(sid, Date.now());
      res.setHeader('Set-Cookie', cookie('', 0));
      return {};
    },
  };

  const readBody = async req => {
    let s = '';
    for await (const c of req) { s += c; if (s.length > 20000) throw new UserError('Request is too large.'); }
    try { return JSON.parse(s || '{}') || {}; } catch { throw new UserError('Request is not valid.'); }
  };

  async function api(req, res, name) {
    const send = (code, body) => { res.writeHead(code, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); res.end(JSON.stringify(body)); };
    // A JSON content type cannot be sent cross-site without a CORS preflight, which this server never grants.
    if (req.method !== 'POST' || !/^application\/json/.test(req.headers['content-type'] || '')) return send(405, { error: 'Not allowed.' });
    try {
      const args = await readBody(req);
      const sid = sha(/(?:^|;\s*)sid=([\w-]+)/.exec(req.headers.cookie || '')?.[1] || '');
      const ip = req.socket.remoteAddress;
      if (name === 'login' || name === 'signup') limit(name + ip, 60);
      if (name === 'peek' || name === 'claim') limit('code' + ip, 200);
      const out = Object.hasOwn(auth, name)
        ? await auth[name](req, res, args, sid)
        : run(store, q.session.get(sid, Date.now())?.user, name, args, { testPayments });
      send(200, out);
    } catch (e) {
      if (e instanceof UserError) return send(400, { error: e.message });
      console.error(e);
      send(500, { error: 'Something went wrong on our side. Please try again.' });
    }
  }

  return http.createServer(async (req, res) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Referrer-Policy', 'same-origin');
    try {
      const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (url.startsWith('/api/')) return await api(req, res, url.slice(5));
      const file = path.join(ROOT, url === '/' ? 'index.html' : url);
      if (!file.startsWith(ROOT + path.sep) || !TYPES[path.extname(file)]) throw 0;
      let body = await readFile(file);
      if (file.endsWith('index.html')) {
        body = String(body).replace('name="backend" content="demo"', `name="backend" content="server" data-test-payments="${testPayments ? 1 : ''}"`);
        res.setHeader('Content-Security-Policy', CSP);
      }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)], 'Cache-Control': url.startsWith('/vendor/') ? 'max-age=86400' : 'no-cache' });
      res.end(body);
    } catch {
      if (!res.headersSent) res.writeHead(404, { 'Content-Type': 'text/plain' });
      res.end('Not found');
    }
  });
}

if (process.argv[1] === import.meta.filename) {
  const dir = process.env.DATA_DIR || path.join(import.meta.dirname, 'data');
  await mkdir(dir, { recursive: true });
  const testPayments = process.env.TEST_PAYMENTS === '1', port = process.env.PORT || 3000;
  createApp({ store: sqliteStore(path.join(dir, 'guldasta.db')), testPayments, secureCookies: process.env.SECURE_COOKIES === '1' })
    .listen(port, () => console.log(`Guldasta on http://localhost:${port}${testPayments ? ' (test payments: nobody is charged)' : ''}`));
}
