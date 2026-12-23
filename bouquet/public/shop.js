// The shop's rules: buying, gifting, claiming and returning for tokens.
// The server runs these against SQLite; the browser demo runs the same code against localStorage.
// A store gives: get(kind,id), put(kind,row), list(kind,owner), and tx(fn) which commits all or nothing.
import { checkDesign, priceOf, UserError } from './catalog.js';

const ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // 32 symbols, no 0/O/1/I
const random = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => ALPHABET[b % 32]).join('');
export const newId = () => random(16);
const fail = m => { throw new UserError(m); };
const text = (v, max) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
const cleanCode = v => text(v, 40).toUpperCase().replace(/[^A-Z0-9]/g, '');

const mustUser = (s, id) => (id && s.get('user', id)) || fail('Please sign in first.');
const mustOwn = (s, uid, id) => {
  const b = s.get('bouquet', text(id, 40));
  if (!b || b.owner !== uid) fail('This bouquet is not in your collection.');
  if (b.status === 'gifted') fail('This bouquet is waiting to be opened. Cancel the gift first.');
  if (b.status !== 'kept') fail('This bouquet was already returned.');
  return b;
};
const move = (s, user, tokens, note) => {
  if (user.tokens + tokens < 0) fail('You do not have enough tokens.');
  user.tokens += tokens;
  s.put('user', user);
  s.put('entry', { id: newId(), owner: user.id, at: Date.now(), tokens, note, balance: user.tokens });
};
const openGift = (s, code) => {
  const g = s.get('gift', cleanCode(code));
  if (!g) fail('No gift has this code. Check it and try again.');
  if (g.status !== 'waiting') fail(g.status === 'opened' ? 'This gift has already been opened.' : 'The sender cancelled this gift.');
  return g;
};
const saveGift = (s, me, a, extra) => {
  const g = { id: random(12), owner: me.id, from: me.name, to: text(a.to, 40), message: text(a.message, 280), at: Date.now(), status: 'waiting', ...extra };
  s.put('gift', g);
  return g;
};
const newest = l => l.sort((a, b) => b.at - a.at);

export const actions = {
  me(s, uid) {
    const u = uid && s.get('user', uid);
    if (!u) return { user: null };
    return {
      user: { name: u.name, tokens: u.tokens },
      bouquets: newest(s.list('bouquet', uid)).filter(b => b.status !== 'returned'),
      gifts: newest(s.list('gift', uid)),
      entries: newest(s.list('entry', uid)).slice(0, 50),
    };
  },

  buy(s, uid, a, env) {
    const me = mustUser(s, uid);
    const design = checkDesign(a.design);
    const price = priceOf(design);
    if (a.expect !== price) fail(`The price is now ₹${price}. Please check and buy again.`);
    const tokens = a.useTokens ? Math.min(me.tokens, price) : 0;
    const cash = price - tokens;
    if (cash && !env.testPayments) fail('Online payment is not connected yet. You can still buy with tokens.');
    const b = { id: newId(), owner: uid, at: Date.now(), status: 'kept', name: text(a.name, 40) || 'My bouquet', design, value: price, maker: me.name };
    s.put('bouquet', b);
    if (tokens) move(s, me, -tokens, `Bought ${b.name}`);
    return { bouquet: b, tokens, cash };
  },

  returnBouquet(s, uid, a) {
    const me = mustUser(s, uid), b = mustOwn(s, uid, a.id);
    s.put('bouquet', { ...b, status: 'returned' });
    move(s, me, b.value, `Returned ${b.name}`);
    return { tokens: b.value };
  },

  gift(s, uid, a) {
    const me = mustUser(s, uid), b = mustOwn(s, uid, a.id);
    s.put('bouquet', { ...b, status: 'gifted' });
    return { gift: saveGift(s, me, a, { bouquet: b.id, title: b.name }) };
  },

  giftTokens(s, uid, a) {
    const me = mustUser(s, uid);
    if (!Number.isInteger(a.tokens) || a.tokens < 1) fail('Enter a whole number of tokens.');
    move(s, me, -a.tokens, `Gift to ${text(a.to, 40) || 'someone'}`);
    return { gift: saveGift(s, me, a, { tokens: a.tokens, title: `${a.tokens} tokens` }) };
  },

  cancelGift(s, uid, a) {
    const me = mustUser(s, uid), g = openGift(s, a.code);
    if (g.owner !== uid) fail('Only the sender can cancel this gift.');
    s.put('gift', { ...g, status: 'cancelled' });
    if (g.bouquet) s.put('bouquet', { ...s.get('bouquet', g.bouquet), status: 'kept' });
    else move(s, me, g.tokens, 'Cancelled gift');
    return {};
  },

  // Anyone holding the code may look before signing in; the code itself is the secret.
  peek(s, uid, a) {
    const g = openGift(s, a.code);
    return { code: g.id, from: g.from, to: g.to, message: g.message, tokens: g.tokens, mine: g.owner === uid,
      bouquet: g.bouquet ? s.get('bouquet', g.bouquet) : null };
  },

  claim(s, uid, a) {
    const me = mustUser(s, uid), g = openGift(s, a.code);
    if (g.owner === uid) fail('This is your own gift. Share the code, or cancel it from Gifts.');
    s.put('gift', { ...g, status: 'opened', openedBy: me.name });
    if (g.bouquet) s.put('bouquet', { ...s.get('bouquet', g.bouquet), owner: uid, status: 'kept', at: Date.now(), from: g.from, message: g.message });
    else move(s, me, g.tokens, `Gift from ${g.from}`);
    return { bouquet: g.bouquet || null, tokens: g.tokens || 0 };
  },
};

export function run(store, uid, name, args, env) {
  if (!Object.hasOwn(actions, name)) fail('Unknown request.');
  return store.tx(() => actions[name](store, uid, args && typeof args === 'object' ? args : {}, env));
}
