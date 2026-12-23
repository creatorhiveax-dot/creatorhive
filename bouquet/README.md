# Guldasta

A bouquet studio: people build a bouquet from 3D flowers, buy it, keep it, gift it by code, and return it for tokens to spend on another. It is separate from the creatorchahiye.com pages in this repository.

## Run

Needs Node 22.13 or newer. There is nothing to install.

    npm run dev     # http://localhost:3000, with test payments (nobody is charged)
    npm test

`npm start` runs with payments closed: bouquets can only be bought with tokens until a payment gateway is added.

| Variable | Meaning |
| --- | --- |
| `PORT` | Port, 3000 by default |
| `DATA_DIR` | Folder for the SQLite file, `./data` by default. It must be on a disk that survives restarts |
| `TEST_PAYMENTS=1` | Accept the money part of a purchase without charging. Never set this on the live site |
| `SECURE_COOKIES=1` | Set this when the site is served over HTTPS |

## Files

- `public/catalog.js`: flowers, colours, materials and **all prices**
- `public/shop.js`: the rules for buying, gifting, claiming and returning
- `server.js`: accounts, sessions, SQLite, and the API around `shop.js`
- `public/flowers.js`: the 3D flowers, wraps, ribbons and lighting (three.js, in `public/vendor`)
- `public/api.js`: opened without the server, the page runs as a demo that saves to the browser only

## Before going live

- Connect a payment gateway. The place is `buy` in `shop.js`, where `cash` is above zero: create the order and verify the payment on the server before the bouquet is saved.
- Password reset and email confirmation are not built.
- Rate limits are per connecting address. Behind a reverse proxy every visitor shares one address, so do the limiting at the proxy.
- One token is worth one rupee and has no expiry. Ask an accountant about the rules for stored value and tax on returns.
