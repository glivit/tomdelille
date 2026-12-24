# Tom De Lille, osteopathie Knokke

Statische website (NL + FR) voor de praktijk van Tom De Lille. Draait als
Cloudflare Worker `tomdelille`. Een push naar `main` zet de site meteen online,
een push naar een andere branch geeft een testadres.

## Structuur

- `public/` de website zelf (HTML, CSS, JS, foto's). Geen build-stap.
- `public/_redirects` oude WordPress-adressen naar de nieuwe pagina's
- `public/_headers` beveiliging en caching
- `src/worker.js` www-redirect en contactformulier (`/api/contact`)
- `wrangler.jsonc` Cloudflare-instellingen

## Contactformulier

Mailt naar delille.tom@gmail.com via Cloudflare Email Sending. Eenmalig nodig:

1. Compute > Email Service > Email Sending > Onboard Domain: `tomdelille.be`
2. delille.tom@gmail.com toevoegen als destination address en bevestigen via de
   mail die daar toekomt

Email Routing niet aanzetten: dat vervangt de MX-records van de bestaande mail.

## Domein

`tomdelille.be` en `www.tomdelille.be` koppelen als Custom Domain van de Worker
(Settings > Domains & Routes). De Worker stuurt www door naar het hoofddomein.

## Lokaal testen

```sh
npx wrangler dev
```
