import { FLOWERS, WRAPS, RIBBONS, PRESETS, MAX_STEMS, priceOf } from './catalog.js';
import { call, isDemo, testPayments, demoPeople } from './api.js';

const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const rs = n => '₹' + n.toLocaleString('en-IN');
const day = t => new Date(t).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
const DRAFT = 'guldasta-draft';

/* ---------- state ---------- */
let me = { user: null, bouquets: [], gifts: [], entries: [] };
let studio = null, picked = ['rose', 'red'], history = [];
const fromPreset = p => structuredClone({ stems: p.stems, wrap: p.wrap, ribbon: p.ribbon, seed: 1 });
let design = fromPreset(PRESETS[1]);
try {
  const d = JSON.parse(localStorage.getItem(DRAFT));
  if (d && d.stems.every(s => FLOWERS[s[0]].colors[s[1]]) && WRAPS[d.wrap[0]].colors[d.wrap[1]] && RIBBONS[d.ribbon[0]].colors[d.ribbon[1]]) design = d;
} catch { /* no usable draft */ }

const count = () => design.stems.reduce((a, s) => a + s[2], 0);
const describe = d => d.stems.map(([t, c, n]) => `${n} ${FLOWERS[t].colors[c][0].toLowerCase()} ${FLOWERS[t].name.toLowerCase()}`).join(', ');
let toastTimer;
const toast = m => { $('toast').textContent = m; clearTimeout(toastTimer); toastTimer = setTimeout(() => $('toast').textContent = '', 3500); };

/* ---------- the builder ---------- */
let queued = false;
function redraw() {
  if (!studio || queued) return;
  queued = true;
  requestAnimationFrame(() => {
    queued = false;
    studio.show(count() ? design : null);
    $('stage-msg').textContent = count() ? '' : 'Pick a flower to begin.';
  });
}
function change(fn) {
  history.push(structuredClone(design)); if (history.length > 50) history.shift();
  fn(); drawPanel(); redraw(); keepDraft();
}
const keepDraft = () => { try { localStorage.setItem(DRAFT, JSON.stringify(design)); } catch { /* not kept */ } };
const dot = hex => `<i style="background:${hex}"></i>`;
const pressed = b => `aria-pressed="${!!b}"`;

function materials(cat, field) {
  const [k, c] = design[field];
  return `<div class="chips">${Object.entries(cat).map(([id, m]) => `<button type="button" data-act="mat" data-f="${field}" data-k="${id}" ${pressed(id === k)}>${m.name} <small>${rs(m.price)}</small></button>`).join('')}</div>
    <div class="sw">${Object.entries(cat[k].colors).map(([id, [n, hex]]) => `<button type="button" data-act="matcol" data-f="${field}" data-c="${id}" ${pressed(id === c)}>${dot(hex)}${n}</button>`).join('')}</div>`;
}
function drawPanel() {
  const n = count(), [t, c] = picked, f = FLOWERS[t];
  document.querySelectorAll('#flowers button').forEach(b => b.setAttribute('aria-pressed', b.dataset.t === t));
  const full = n >= MAX_STEMS ? 'disabled' : '';
  $('picker').innerHTML = `<b>${f.name}, ${rs(f.price)} a stem</b>
    <div class="sw">${Object.entries(f.colors).map(([id, [name, hex]]) => `<button type="button" data-act="colour" data-c="${id}" ${pressed(id === c)}>${dot(hex)}${name}</button>`).join('')}</div>
    <div class="add">${[1, 3, 5].map(k => `<button type="button" data-act="add" data-n="${k}" ${k === 1 ? 'class="main"' : ''} ${full}>Add ${k}</button>`).join('')}</div>`;
  $('count').textContent = `${n} of ${MAX_STEMS} stems`;
  $('lines').innerHTML = design.stems.map(([t, c, k], i) => `<li>${dot(FLOWERS[t].colors[c][1])}<span class="nm">${FLOWERS[t].name} <small>${FLOWERS[t].colors[c][0]}</small></span>
    <span class="step"><button type="button" data-act="step" data-i="${i}" data-n="-1" aria-label="Remove one ${FLOWERS[t].name}">−</button><b>${k}</b><button type="button" data-act="step" data-i="${i}" data-n="1" aria-label="Add one ${FLOWERS[t].name}" ${full}>+</button></span>
    <span class="rs">${rs(FLOWERS[t].price * k)}</span></li>`).join('') || '<li>No flowers yet.</li>';
  $('wrap').innerHTML = materials(WRAPS, 'wrap');
  $('ribbon').innerHTML = materials(RIBBONS, 'ribbon');
  $('total').textContent = rs(priceOf(design));
  $('split').textContent = me.user?.tokens ? `You have ${me.user.tokens} tokens` : 'Flowers, wrap and ribbon';
  document.querySelector('[data-act=checkout]').disabled = !n;
  $('undo').disabled = !history.length;
}
// Re-rendering replaces the pressed button, so keyboard focus is put back on its twin.
function keepFocus(b, fn) {
  const key = b.dataset.act && JSON.stringify(b.dataset);
  fn();
  if (key && !b.isConnected) [...document.querySelectorAll('[data-act]')].find(x => JSON.stringify(x.dataset) === key)?.focus({ preventScroll: true });
}

const builder = {
  preset: d => change(() => { design = fromPreset(PRESETS[d.i]); }),
  flower: d => { picked = [d.t, Object.keys(FLOWERS[d.t].colors)[0]]; drawPanel(); },
  colour: d => { picked[1] = d.c; drawPanel(); const img = document.querySelector(`#flowers [data-t=${picked[0]}] img`); if (studio) img.src = studio.thumb(...picked); },
  add: d => { const n = Math.min(+d.n, MAX_STEMS - count()); if (n > 0) change(() => { const s = design.stems.find(s => s[0] === picked[0] && s[1] === picked[1]); s ? s[2] += n : design.stems.push([...picked, n]); }); },
  step: d => { if (d.n === '1' && count() >= MAX_STEMS) return; change(() => { const s = design.stems[d.i]; s[2] += +d.n; if (s[2] < 1) design.stems.splice(d.i, 1); }); },
  mat: d => change(() => { const cat = d.f === 'wrap' ? WRAPS : RIBBONS; design[d.f] = [d.k, Object.keys(cat[d.k].colors)[0]]; }),
  matcol: d => change(() => { design[d.f][1] = d.c; }),
  shuffle: () => change(() => { design.seed = design.seed % 9999 + 1; }),
  undo: () => { if (history.length) { design = history.pop(); drawPanel(); redraw(); keepDraft(); } },
  turn: d => { if (studio) { studio.yaw += d.v * .4; studio.draw(); } },
  zoom: d => { if (studio) { studio.zoom = Math.min(2.2, Math.max(.8, studio.zoom * (d.v > 0 ? 1.2 : 1 / 1.2))); studio.draw(); } },
};

function stageInput() {
  const c = $('scene'); let last = null, spin = 0, frame = 0;
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const glide = () => { spin *= .94; studio.yaw += spin; studio.draw(); frame = Math.abs(spin) > .001 ? requestAnimationFrame(glide) : 0; };
  c.addEventListener('pointerdown', e => { last = [e.clientX, e.clientY]; spin = 0; cancelAnimationFrame(frame); c.setPointerCapture(e.pointerId); });
  c.addEventListener('pointermove', e => {
    if (!last) return;
    spin = (e.clientX - last[0]) * .008; studio.yaw += spin;
    if (e.pointerType === 'mouse') studio.pitch = Math.min(1.25, Math.max(.08, studio.pitch + (e.clientY - last[1]) * .005));
    last = [e.clientX, e.clientY]; studio.draw();
  });
  const up = () => { if (last && !calm.matches && Math.abs(spin) > .004) frame = requestAnimationFrame(glide); last = null; };
  c.addEventListener('pointerup', up); c.addEventListener('pointercancel', () => { last = null; });
  c.addEventListener('keydown', e => {
    const k = { ArrowLeft: [-.2, 0], ArrowRight: [.2, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1] }[e.key];
    if (k) { e.preventDefault(); studio.yaw += k[0]; studio.pitch = Math.min(1.25, Math.max(.08, studio.pitch + k[1])); studio.draw(); }
  });
}

/* ---------- pictures of saved bouquets ---------- */
const shots = new Map();
const nextFrame = () => new Promise(r => setTimeout(r, 0));
let shooting = Promise.resolve();
function fillShots() {
  shooting = shooting.then(async () => {
    for (const img of document.querySelectorAll('img[data-shot]')) {
      const { shot } = img.dataset, b = bouquetById(shot);
      if (!studio || !b || !img.isConnected) continue;
      if (!shots.has(shot)) { shots.set(shot, studio.snapshot(b.design)); await nextFrame(); }
      img.src = shots.get(shot); img.removeAttribute('data-shot');
    }
  }).catch(console.error);
}
let peeked = null;
const bouquetById = id => me.bouquets?.find(b => b.id === id) || (peeked?.bouquet?.id === id ? peeked.bouquet : null);
const BLANK = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';
const shot = b => `<img class="shot" data-shot="${esc(b.id)}" src="${BLANK}" alt="${esc(`${b.name}: ${describe(b.design)}`)}">`;

/* ---------- pages ---------- */
const signInCard = what => `<div class="empty"><p>${what}</p><button type="button" class="main" data-act="signin">Sign in</button></div>`;
const pages = {
  collection() {
    if (!me.user) return `<h2>Your collection</h2>${signInCard('Sign in to see the bouquets you have bought or been given.')}`;
    if (!me.bouquets.length) return `<h2>Your collection</h2><div class="empty"><p>No bouquets yet. Make your first one, or open a gift someone sent you.</p><div class="row"><a class="btn" href="#create">Make a bouquet</a><a class="btn" href="#gifts">Open a gift</a></div></div>`;
    return `<h2>Your collection</h2><div class="cards">${me.bouquets.map(b => `<article class="card">${shot(b)}<div>
      <h3>${esc(b.name)}</h3><p><small>${b.from ? `From ${esc(b.from)}, ` : ''}${day(b.at)}. Worth ${b.value} tokens.</small></p>
      ${b.message ? `<p class="quote">“${esc(b.message)}”</p>` : ''}<p>${esc(describe(b.design))}</p>
      ${b.status === 'gifted' ? '<p><b>Gifted, waiting to be opened.</b> The code is in <a href="#gifts">Gifts</a>.</p>'
        : `<div class="row"><button type="button" class="main" data-act="gift" data-id="${b.id}">Give</button><button type="button" data-act="giveback" data-id="${b.id}">Return</button><button type="button" data-act="remake" data-id="${b.id}">Make another</button></div>`}
      </div></article>`).join('')}</div>`;
  },
  gifts() {
    const STATUS = { waiting: 'Waiting to be opened', opened: 'Opened', cancelled: 'Cancelled' };
    return `<h2>Gifts</h2><div class="split"><form class="box" data-form="open"><h3>Open a gift</h3>
      <label>Gift code<input id="gift-code" name="code" autocomplete="off" autocapitalize="characters" maxlength="40" required></label><p class="err"></p><button class="main">Open gift</button></form>
      <div><h3>Gifts you sent</h3>${!me.user ? '<p>Sign in to see them.</p>' : me.gifts.length ? `<ul class="list">${me.gifts.map(g => `<li><span><b>${esc(g.title)}</b>${g.to ? ` for ${esc(g.to)}` : ''}<br><small>${STATUS[g.status]}${g.openedBy ? ` by ${esc(g.openedBy)}` : ''}, sent ${day(g.at)}</small></span>
        ${g.status === 'waiting' ? `<span class="row"><button type="button" data-act="code" data-code="${g.id}">Show code</button><button type="button" data-act="cancel" data-code="${g.id}">Cancel</button></span>` : ''}</li>`).join('')}</ul>` : '<p>None yet. Choose Give on a bouquet in your collection, or send tokens from your wallet.</p>'}</div></div>`;
  },
  wallet() {
    if (!me.user) return `<h2>Wallet</h2>${signInCard('Sign in to see your tokens.')}`;
    return `<h2>Wallet</h2><div class="split"><div class="box"><p class="big">${me.user.tokens}</p><p>tokens, worth ${rs(me.user.tokens)} of flowers. Return a bouquet to get more.</p>
      <a class="btn main" href="#create">Spend on a bouquet</a><button type="button" data-act="sendtokens" ${me.user.tokens ? '' : 'disabled'}>Give tokens to someone</button></div>
      <div><h3>Token history</h3>${me.entries.length ? `<ul class="list">${me.entries.map(e => `<li><span>${esc(e.note)}<br><small>${day(e.at)}</small></span><b>${e.tokens > 0 ? '+' : '−'}${Math.abs(e.tokens)}</b></li>`).join('')}</ul>` : '<p>Nothing yet. Returned bouquets and token gifts show up here.</p>'}</div></div>`;
  },
  open() {
    if (!peeked) return '<h2>Opening your gift…</h2>';
    if (peeked.error) return `<h2>This gift did not open</h2><div class="box"><p>${esc(peeked.error)}</p><a class="btn" href="#gifts">Enter another code</a></div>`;
    const g = peeked;
    return `<div class="split">${g.bouquet ? shot(g.bouquet) : `<div class="empty"><p class="big" style="color:#fff">${g.tokens}</p><p>tokens to spend on flowers</p></div>`}
      <div class="box"><h2>${g.to ? `${esc(g.to)}, a` : 'A'} gift from ${esc(g.from)}</h2>${g.message ? `<p class="quote">“${esc(g.message)}”</p>` : ''}
      ${g.bouquet ? `<p><b>${esc(g.bouquet.name)}</b><br>${esc(describe(g.bouquet.design))}</p>` : ''}
      ${g.mine ? '<p>You sent this gift. It is waiting for the other person to open it.</p>' : `<button type="button" class="main" data-act="claim">Accept gift</button><p><small>${me.user ? `It will go to ${esc(me.user.name)}.` : 'You will be asked to sign in, so the gift has somewhere to live.'}</small></p>`}</div></div>`;
  },
};
let view = 'create';
function drawPage() {
  $('who').textContent = me.user ? `${me.user.name}, ${me.user.tokens} tokens` : 'Sign in';
  if (pages[view]) { $('view-' + view).innerHTML = pages[view](); fillShots(); }
  drawPanel();
}
async function route() {
  const hash = location.hash.slice(1), code = /^gift-(\w+)$/.exec(hash)?.[1];
  const next = code ? 'open' : pages[hash] && hash !== 'open' ? hash : 'create';
  if (next !== view) scrollTo(0, 0);
  view = next;
  for (const v of ['create', ...Object.keys(pages)]) $('view-' + v).hidden = v !== view;
  document.querySelectorAll('nav a').forEach(a => a.hash === '#' + view ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  if (code) {
    peeked = null; drawPage();
    try { peeked = await call('peek', { code }); } catch (e) { peeked = { error: e.message }; }
    if (view !== 'open') return;
  }
  drawPage();
}
const go = h => { if (location.hash === '#' + h) route(); else location.hash = h; };
async function refresh() { me = { bouquets: [], gifts: [], entries: [], ...(await call('me')) }; drawPage(); }

/* ---------- dialogs ---------- */
const dlg = $('dlg');
let afterSignIn = null, onSubmit = null;
function dialog(title, body, submit) { dlg.innerHTML = `<h2 id="dlg-title">${title}</h2>${body}`; onSubmit = submit; if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; }
const close = () => dlg.open && dlg.close();
const actionsRow = (label, id = '') => `<p class="err" role="alert"></p><div class="end"><button type="button" data-act="close">Not now</button><button class="main" ${id}>${label}</button></div>`;

function signIn(then, mode = 'signup') {
  afterSignIn = then || null;
  if (isDemo) {
    const people = demoPeople();
    return dialog('Who are you?', `<form><p>This demo has no passwords. To try gifting, send a gift, then come back here and sign in as someone else.</p>
      ${people.length ? `<div class="chips">${people.map(p => `<button type="button" data-act="as" data-name="${esc(p)}">${esc(p)}</button>`).join('')}</div>` : ''}
      <label>Your name<input id="f-name" name="name" maxlength="40" required autocomplete="off"></label>${actionsRow('Continue')}</form>`, a => finishSignIn('signup', a));
  }
  const up = mode === 'signup';
  dialog(up ? 'Create your account' : 'Welcome back', `<form>${up ? '<label>Your name<input id="f-name" name="name" maxlength="40" required autocomplete="name"></label>' : ''}
    <label>Email<input id="f-email" name="email" type="email" required autocomplete="email"></label>
    <label>Password<input id="f-pass" name="password" type="password" required minlength="8" autocomplete="${up ? 'new-password' : 'current-password'}"></label>
    ${actionsRow(up ? 'Create account' : 'Sign in')}<button type="button" data-act="swap" data-mode="${up ? 'login' : 'signup'}">${up ? 'I already have an account' : 'Create a new account'}</button></form>`, a => finishSignIn(mode, a));
}
async function finishSignIn(name, a) {
  await call(name, a); await refresh();
  const then = afterSignIn; afterSignIn = null; close(); if (then) then();
}
const needUser = fn => me.user ? fn() : signIn(fn);

function checkout() {
  const price = priceOf(design), flowers = price - WRAPS[design.wrap[0]].price - RIBBONS[design.ribbon[0]].price, have = me.user.tokens;
  dialog('Buy this bouquet', `<form><label>Name it<input id="f-title" name="name" maxlength="40" value="My bouquet"></label>
    ${have ? `<label class="tick"><input type="checkbox" id="use-tokens" name="useTokens" checked>Use my tokens (${have})</label>` : ''}
    <div class="sum"><p><span>${count()} stems</span><span>${rs(flowers)}</span></p><p><span>${WRAPS[design.wrap[0]].name}</span><span>${rs(WRAPS[design.wrap[0]].price)}</span></p><p><span>${RIBBONS[design.ribbon[0]].name}</span><span>${rs(RIBBONS[design.ribbon[0]].price)}</span></p>
    ${have ? '<p><span>Tokens</span><span id="s-tok"></span></p>' : ''}<p><span>To pay</span><span id="s-pay"></span></p></div>
    <p id="pay-note"></p>${actionsRow('Buy', 'id="pay"')}</form>`, async a => {
    const out = await call('buy', { design, expect: price, name: a.name, useTokens: !!a.useTokens });
    await refresh();
    dialog('It is yours', `<div class="stack"><p>${esc(out.bouquet.name)} is in your collection.${out.tokens ? ` You used ${out.tokens} tokens.` : ''}</p><div class="end"><button type="button" data-act="see">See collection</button><button type="button" class="main" data-act="gift" data-id="${out.bouquet.id}">Give it to someone</button></div></div>`);
  });
  const sum = () => {
    const t = $('use-tokens')?.checked ? Math.min(have, price) : 0, pay = price - t;
    if ($('s-tok')) $('s-tok').textContent = t ? `−${rs(t)}` : rs(0);
    $('s-pay').textContent = rs(pay);
    $('pay').textContent = pay ? `Pay ${rs(pay)}` : 'Buy with tokens';
    $('pay').disabled = pay > 0 && !testPayments;
    $('pay-note').textContent = !pay ? '' : testPayments ? 'Test payment: no money is taken.' : 'Online payment is not open yet. You can buy with tokens.';
  };
  $('use-tokens')?.addEventListener('change', sum); sum();
}
const giftFields = `<label>Their name<input id="f-to" name="to" maxlength="40" required></label><label>Message<textarea id="f-msg" name="message" maxlength="280"></textarea></label>`;
function giveBouquet(id) {
  const b = bouquetById(id); if (!b) return;
  dialog(`Give ${esc(b.name)}`, `<form>${giftFields}<p>It leaves your collection when they open it. You can cancel before that.</p>${actionsRow('Get gift code')}</form>`, async a => { const { gift } = await call('gift', { ...a, id }); await refresh(); showCode(gift); });
}
function giveTokens() {
  dialog('Give tokens', `<form><label>How many? You have ${me.user.tokens}<input id="f-tok" name="tokens" type="number" min="1" max="${me.user.tokens}" step="1" inputmode="numeric" required></label>${giftFields}${actionsRow('Get gift code')}</form>`, async a => { const { gift } = await call('giftTokens', { ...a, tokens: Number(a.tokens) }); await refresh(); showCode(gift); });
}
function showCode(g) {
  const link = `${location.origin}${location.pathname}#gift-${g.id}`, say = `${me.user.name} sent you flowers. Open them here: ${link}`;
  dialog(g.to ? `Ready for ${esc(g.to)}` : 'Ready to send', `<div class="stack"><p>Whoever opens this code first gets the gift, so send it only to them.</p><p class="code">${g.id}</p>
    ${isDemo ? `<p>In this demo, the code works only in this browser. Sign in as someone else to open it.</p><div class="end"><button type="button" data-act="signin">Switch person</button><button type="button" class="main" data-act="copy" data-text="${g.id}">Copy code</button></div>`
      : `<div class="end"><a class="btn" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(say)}">Send on WhatsApp</a><button type="button" class="main" data-act="copy" data-text="${esc(link)}">Copy link</button></div>`}<button type="button" data-act="close">Done</button></div>`);
}

const deeds = {
  close, signin: () => signIn(), swap: d => signIn(afterSignIn, d.mode), as: d => finishSignIn('signup', { name: d.name }),
  checkout: () => needUser(checkout), see: () => { close(); go('collection'); },
  gift: d => giveBouquet(d.id), sendtokens: giveTokens,
  giveback: d => { const b = bouquetById(d.id); dialog(`Return ${esc(b.name)}?`, `<form><p>You get ${b.value} tokens to spend on other flowers. The bouquet leaves your collection for good.</p>${actionsRow(`Return for ${b.value} tokens`)}</form>`, async () => { const r = await call('returnBouquet', { id: b.id }); await refresh(); close(); toast(`${r.tokens} tokens added to your wallet`); }); },
  remake: d => { const b = bouquetById(d.id); change(() => { design = structuredClone(b.design); }); go('create'); },
  code: d => showCode(me.gifts.find(g => g.id === d.code)),
  cancel: d => dialog('Cancel this gift?', `<form><p>The code stops working and the gift comes back to you.</p>${actionsRow('Cancel gift')}</form>`, async () => { await call('cancelGift', { code: d.code }); await refresh(); close(); toast('Gift cancelled'); }),
  claim: () => needUser(async () => { const g = await call('claim', { code: peeked.code }); await refresh(); toast('The gift is yours'); go(g.bouquet ? 'collection' : 'wallet'); }),
  copy: async d => { try { await navigator.clipboard.writeText(d.text); toast('Copied'); } catch { toast('Could not copy. Select the code and copy it.'); } },
  logout: async () => { await call('logout'); await refresh(); close(); toast('Signed out'); },
};
$('who').addEventListener('click', () => me.user && !isDemo ? dialog(esc(me.user.name), `<div class="stack"><p>${me.user.tokens} tokens in your wallet.</p><div class="end"><button type="button" data-act="close">Close</button><button type="button" class="main" data-act="logout">Sign out</button></div></div>`) : signIn());

document.addEventListener('click', async e => {
  const b = e.target.closest('[data-act]'); if (!b) return;
  const d = { ...b.dataset };
  if (builder[d.act]) return keepFocus(b, () => builder[d.act](d));
  b.disabled = true;
  try { await deeds[d.act](d); } catch (err) { toast(err.message); } finally { b.disabled = false; }
});
document.addEventListener('submit', async e => {
  e.preventDefault();
  const f = e.target, a = Object.fromEntries(new FormData(f)), btn = f.querySelector('.main'), err = f.querySelector('.err');
  if (f.dataset.form === 'open') return go('gift-' + a.code.toUpperCase().replace(/[^A-Z0-9]/g, ''));
  err.textContent = ''; btn.disabled = true;
  try { await onSubmit?.(a); } catch (x) { err.textContent = x.message; } finally { btn.disabled = false; }
});

/* ---------- start ---------- */
$('demo-note').hidden = !isDemo;
$('presets').innerHTML = PRESETS.map((p, i) => `<button type="button" data-act="preset" data-i="${i}">${p.name}</button>`).join('');
$('flowers').innerHTML = Object.entries(FLOWERS).map(([t, f]) => `<button type="button" data-act="flower" data-t="${t}"><img class="thumb" src="${BLANK}" alt=""><span>${f.name}</span><small>${rs(f.price)}</small></button>`).join('');
addEventListener('hashchange', route);
drawPanel(); route(); refresh().catch(e => toast(e.message));
try {
  const { Studio } = await import('./flowers.js');
  studio = new Studio($('scene'));
  const fit = new ResizeObserver(() => { const { clientWidth: w, clientHeight: h } = $('stage'); if (w && h) studio.resize(w, h); });
  studio.resize($('stage').clientWidth, $('stage').clientHeight);
  fit.observe($('stage')); stageInput(); redraw(); fillShots();
  await new Promise(r => setTimeout(r, 60));                    // let the bouquet appear first
  studio.batch(() => { for (const b of document.querySelectorAll('#flowers button')) b.querySelector('img').src = studio.thumb(b.dataset.t, Object.keys(FLOWERS[b.dataset.t].colors)[0]); });
} catch (e) {
  console.error(e); studio = null;
  $('stage-msg').textContent = 'This device could not show the 3D bouquet. You can still choose flowers and buy.';
}
