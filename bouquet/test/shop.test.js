import test from 'node:test';
import assert from 'node:assert/strict';
import { createApp, sqliteStore } from '../server.js';
import { priceOf } from '../public/catalog.js';

const design = { stems: [['rose', 'red', 5], ['lily', 'white', 2]], wrap: ['satin', 'ivory'], ribbon: ['jute', 'natural'], seed: 3 };
const PRICE = 5 * 60 + 2 * 120 + 150 + 15;

async function start(t, opts = { testPayments: true }) {
  const app = createApp({ store: sqliteStore(':memory:'), ...opts });
  await new Promise(r => app.listen(0, r));
  t.after(() => app.close());
  const base = `http://localhost:${app.address().port}`;
  const person = async name => {
    let cookie = '';
    const call = async (path, body = {}) => {
      const r = await fetch(`${base}/api/${path}`, { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify(body) });
      if (r.headers.get('set-cookie')) cookie = r.headers.get('set-cookie').split(';')[0];
      return { status: r.status, ...(await r.json()) };
    };
    if (name) assert.equal((await call('signup', { name, email: `${name}@example.com`, password: 'longenough' })).status, 200);
    return call;
  };
  return { base, person };
}
const buy = (p, extra) => p('buy', { design, expect: PRICE, name: 'Test', ...extra });

test('buy, gift, claim, return, spend tokens, gift again', async t => {
  const { person } = await start(t);
  assert.equal(priceOf(design), PRICE);
  const a = await person('asha'), b = await person('ravi'), guest = await person();
  const { bouquet } = await buy(a);
  const { gift } = await a('gift', { id: bouquet.id, to: 'Ravi', message: 'Hi' });
  assert.equal((await a('returnBouquet', { id: bouquet.id })).status, 400, 'a gifted bouquet cannot be returned too');
  assert.equal((await guest('peek', { code: gift.id })).message, 'Hi');
  assert.equal((await guest('claim', { code: gift.id })).status, 400);
  assert.equal((await a('claim', { code: gift.id })).status, 400);
  assert.equal((await b('claim', { code: gift.id.toLowerCase() })).status, 200);
  assert.equal((await b('claim', { code: gift.id })).status, 400, 'a gift opens once');
  assert.equal((await a('me')).bouquets.length, 0);
  assert.equal((await b('returnBouquet', { id: bouquet.id })).tokens, PRICE);
  assert.equal((await b('returnBouquet', { id: bouquet.id })).status, 400, 'a bouquet returns once');
  const again = await buy(b, { useTokens: true });
  assert.deepEqual([again.tokens, again.cash], [PRICE, 0]);
  assert.equal((await b('me')).user.tokens, 0);
  assert.equal((await b('gift', { id: again.bouquet.id })).status, 200);
});

test('racing requests cannot spend or return twice', async t => {
  const { person } = await start(t);
  const a = await person('asha');
  const { bouquet } = await buy(a);
  await Promise.all(Array.from({ length: 8 }, () => a('returnBouquet', { id: bouquet.id })));
  assert.equal((await a('me')).user.tokens, PRICE);
  const r = await Promise.all(Array.from({ length: 8 }, () => a('giftTokens', { tokens: PRICE })));
  assert.equal(r.filter(x => x.status === 200).length, 1);
  assert.equal((await a('me')).user.tokens, 0);
});

test('token gifts, cancelling, and bad amounts', async t => {
  const { person } = await start(t);
  const a = await person('asha'), b = await person('ravi');
  await a('returnBouquet', { id: (await buy(a)).bouquet.id });
  for (const tokens of [-5, 0, 1.5, '10', PRICE + 1, null]) assert.equal((await a('giftTokens', { tokens })).status, 400);
  const g1 = (await a('giftTokens', { tokens: 100 })).gift;
  assert.equal((await b('cancelGift', { code: g1.id })).status, 400);
  await b('claim', { code: g1.id });
  assert.equal((await b('me')).user.tokens, 100);
  const g2 = (await a('giftTokens', { tokens: 50 })).gift;
  await a('cancelGift', { code: g2.id });
  assert.equal((await a('cancelGift', { code: g2.id })).status, 400);
  assert.equal((await a('me')).user.tokens, PRICE - 100);
});

test('the server decides price, ownership and design', async t => {
  const { person, base } = await start(t);
  const a = await person('asha'), b = await person('ravi'), guest = await person();
  assert.equal((await a('buy', { design, expect: 1 })).status, 400);
  for (const stems of [[], [['rose', 'red', -1]], [['rose', 'red', 31]], [['rose', '__proto__', 1]], [['constructor', 'red', 1]], [['rose', 'red', 20], ['rose', 'red', 20]]])
    assert.equal((await a('buy', { design: { ...design, stems }, expect: PRICE })).status, 400);
  const { bouquet } = await buy(a);
  assert.equal((await b('returnBouquet', { id: bouquet.id })).status, 400);
  assert.equal((await b('gift', { id: bouquet.id })).status, 400);
  assert.equal((await buy(guest)).status, 400);
  assert.equal((await a('constructor')).status, 400);
  assert.equal((await fetch(`${base}/..%2fserver.js`)).status, 404);
});

test('money is refused until payments are connected; sign-in checks the password', async t => {
  const { person } = await start(t, { testPayments: false });
  const a = await person('asha'), x = await person();
  assert.match((await buy(a)).error, /not connected/);
  assert.equal((await x('login', { email: 'asha@example.com', password: 'wrongwrong' })).status, 400);
  assert.equal((await x('login', { email: 'ASHA@example.com', password: 'longenough' })).status, 200);
  assert.equal((await x('me')).user.name, 'asha');
  await x('logout');
  assert.equal((await x('me')).user, null);
});
