// Prices are in rupees. One token is worth one rupee.
// Colour is [petal, inner/base, tip/edge]; the 3D models read these directly.
export const MAX_STEMS = 30;

export const FLOWERS = {
  rose: { name: 'Rose', price: 60, colors: {
    red: ['Deep red', '#a30a1c', '#5c0310', '#c01a2c'], pink: ['Blush pink', '#eda0ae', '#d76b83', '#f7ccd2'],
    white: ['Ivory', '#f6efdf', '#e6dcae', '#fffaf0'], yellow: ['Yellow', '#f4c22c', '#e09010', '#f9d75f'],
    peach: ['Peach', '#f3a57a', '#e4713f', '#f9cdae'], lavender: ['Lavender', '#b494cc', '#8a62ab', '#cfb8df'] } },
  tulip: { name: 'Tulip', price: 80, colors: {
    red: ['Red', '#c4161c', '#e3b325', '#d93a2b'], yellow: ['Yellow', '#f5c518', '#b9b32c', '#fbdc55'],
    purple: ['Purple', '#6b2a7a', '#d8cfe0', '#8a4a9b'], pink: ['Pink', '#e77fa4', '#f6ecd8', '#f3aec5'],
    white: ['White', '#f5f3ea', '#c9d49a', '#ffffff'] } },
  lily: { name: 'Lily', price: 120, colors: {
    white: ['White', '#f8f5ec', '#c6d38a', '#ffffff'], pink: ['Stargazer pink', '#d9417c', '#c02460', '#f7dbe4'],
    orange: ['Tiger orange', '#ee7716', '#d95408', '#f69a3c'] } },
  sunflower: { name: 'Sunflower', price: 90, colors: {
    yellow: ['Golden', '#f6b30c', '#d97a06', '#fbcb30'], rust: ['Rust', '#a8431a', '#5f1d0c', '#d98a26'] } },
  peony: { name: 'Peony', price: 180, colors: {
    pink: ['Pink', '#e88eab', '#cf5680', '#f3bfcf'], white: ['Cream', '#f8f0e2', '#eed9b6', '#fffaf2'],
    coral: ['Coral', '#f0746a', '#e2503f', '#f8b09c'], wine: ['Wine', '#8a1538', '#560a20', '#ab3357'] } },
  gerbera: { name: 'Gerbera', price: 45, colors: {
    orange: ['Orange', '#f0701a', '#d84a08', '#f79440'], pink: ['Hot pink', '#e2286e', '#b51450', '#f0669a'],
    red: ['Red', '#c81420', '#8c0812', '#dd3a3a'], white: ['White', '#f8f6f0', '#e7e2c4', '#ffffff'],
    yellow: ['Yellow', '#f7c91e', '#eba50c', '#fbdc58'] } },
  carnation: { name: 'Carnation', price: 40, colors: {
    red: ['Red', '#bb1226', '#7d0716', '#d23648'], pink: ['Pink', '#f0a3bb', '#dd7898', '#f9cfdb'],
    white: ['White', '#f8f5ee', '#dfe2bd', '#ffffff'], bicolor: ['Two-tone', '#f4e6df', '#e9d7c5', '#c2264d'] } },
  orchid: { name: 'Orchid', price: 150, colors: {
    purple: ['Purple', '#a33a9b', '#6c1768', '#c873c0'], white: ['White', '#f8f7f3', '#dfe3bf', '#ffffff'],
    pink: ['Pink', '#eba6c6', '#cf5490', '#f6d3e2'] } },
  hydrangea: { name: 'Hydrangea', price: 160, colors: {
    blue: ['Blue', '#7b9bd8', '#a9b7e2', '#94b2e6'], pink: ['Pink', '#e79bbd', '#edc9d5', '#f0b9cf'],
    white: ['White', '#f1f2e6', '#d8e0b8', '#fbfbf4'] } },
  marigold: { name: 'Marigold', price: 20, colors: {
    orange: ['Orange', '#ee7a08', '#c94c02', '#f99a1c'], yellow: ['Yellow', '#f8c010', '#e08c04', '#fdd43c'] } },
  lavender: { name: 'Lavender', price: 35, colors: { purple: ['Purple', '#7a62b0', '#4d3c82', '#9d88cc'] } },
  gypsophila: { name: "Baby's breath", price: 30, colors: {
    white: ['White', '#fbfaf6', '#e8ead2', '#ffffff'], pink: ['Pink', '#f3bfd0', '#e092ac', '#f9dbe5'] } },
  eucalyptus: { name: 'Eucalyptus', price: 25, colors: { green: ['Silver green', '#7f9c88', '#5e7f6a', '#a4b9a6'] } },
};

export const WRAPS = {
  kraft: { name: 'Kraft paper', price: 40, colors: { natural: ['Natural', '#b98d5e'], black: ['Black', '#46423f'], white: ['White', '#ece7dc'] } },
  matte: { name: 'Matte paper', price: 60, colors: { blush: ['Blush', '#e8b9b8'], sage: ['Sage', '#9fb099'], cream: ['Cream', '#f0e6d0'], navy: ['Navy', '#1f2c4d'] } },
  satin: { name: 'Satin', price: 150, colors: { ivory: ['Ivory', '#efe4cf'], rose: ['Rose', '#c9627a'], emerald: ['Emerald', '#0f5c46'], black: ['Black', '#343236'] } },
  organza: { name: 'Organza', price: 120, colors: { white: ['White', '#f7f4ee'], pink: ['Pink', '#efadc3'], lilac: ['Lilac', '#bba6da'] } },
  burlap: { name: 'Burlap jute', price: 90, colors: { natural: ['Natural', '#b0925f'], brown: ['Brown', '#79573a'] } },
  velvet: { name: 'Velvet', price: 220, colors: { wine: ['Wine', '#5e0d22'], midnight: ['Midnight', '#17204a'], forest: ['Forest', '#123b28'] } },
};

export const RIBBONS = {
  satin: { name: 'Satin ribbon', price: 30, colors: { ivory: ['Ivory', '#f2e8d4'], red: ['Red', '#b01024'], pink: ['Pink', '#e58fa8'], gold: ['Gold', '#c89a3c'], black: ['Black', '#1d1b1e'] } },
  velvet: { name: 'Velvet ribbon', price: 50, colors: { wine: ['Wine', '#6a0f26'], green: ['Green', '#174a33'], navy: ['Navy', '#1a2550'] } },
  jute: { name: 'Jute twine', price: 15, colors: { natural: ['Natural', '#a98554'] } },
};

export const PRESETS = [
  { name: 'Classic red', stems: [['rose', 'red', 12], ['gypsophila', 'white', 5], ['eucalyptus', 'green', 3]], wrap: ['kraft', 'black'], ribbon: ['satin', 'red'] },
  { name: 'Garden blush', stems: [['peony', 'pink', 3], ['rose', 'peach', 5], ['hydrangea', 'white', 2], ['tulip', 'pink', 3], ['eucalyptus', 'green', 4]], wrap: ['matte', 'blush'], ribbon: ['satin', 'ivory'] },
  { name: 'Haldi morning', stems: [['marigold', 'orange', 7], ['marigold', 'yellow', 6], ['sunflower', 'yellow', 3], ['gerbera', 'orange', 3], ['gypsophila', 'white', 3]], wrap: ['burlap', 'natural'], ribbon: ['jute', 'natural'] },
  { name: 'Monsoon blue', stems: [['hydrangea', 'blue', 3], ['orchid', 'purple', 4], ['rose', 'lavender', 5], ['lavender', 'purple', 5], ['lily', 'white', 2]], wrap: ['organza', 'lilac'], ribbon: ['velvet', 'navy'] },
];

const has = (o, k) => typeof k === 'string' && Object.hasOwn(o, k);

/** Returns a clean copy of an untrusted design, or throws a message people can act on. */
export function checkDesign(d) {
  const bad = m => { throw new UserError(m); };
  if (!d || !Array.isArray(d.stems) || !d.stems.length) bad('Add at least one flower first.');
  const merged = new Map();
  for (const s of d.stems) {
    const [t, c, n] = Array.isArray(s) ? s : [];
    if (!has(FLOWERS, t) || !has(FLOWERS[t].colors, c) || !Number.isInteger(n) || n < 1 || n > MAX_STEMS) bad('That flower is not available.');
    merged.set(t + '/' + c, [t, c, (merged.get(t + '/' + c)?.[2] || 0) + n]);
  }
  const stems = [...merged.values()];
  if (stems.reduce((a, s) => a + s[2], 0) > MAX_STEMS) bad(`A bouquet holds up to ${MAX_STEMS} stems.`);
  const pick = (cat, v, what) => {
    const [k, c] = Array.isArray(v) ? v : [];
    if (!has(cat, k) || !has(cat[k].colors, c)) bad(`Choose a ${what}.`);
    return [k, c];
  };
  const seed = Number.isInteger(d.seed) && d.seed >= 0 && d.seed < 1e6 ? d.seed : 1;
  return { stems, wrap: pick(WRAPS, d.wrap, 'wrap'), ribbon: pick(RIBBONS, d.ribbon, 'ribbon'), seed };
}

export const flowersCost = d => d.stems.reduce((a, [t, , n]) => a + FLOWERS[t].price * n, 0);
export const priceOf = d => flowersCost(d) + WRAPS[d.wrap[0]].price + RIBBONS[d.ribbon[0]].price;

/** An error whose message is safe and useful to show to the person. */
export class UserError extends Error {}
