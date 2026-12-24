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
- `templates/` sjablonen voor nieuwe pagina's (niet online)
- `scripts/check.py` controle van links, sitemap en vertalingen

## Nieuwe pagina toevoegen

1. `templates/pagina-nl.html` kopiëren naar `public/naam.html`, en
   `templates/pagina-fr.html` naar `public/fr/nom.html`
2. Alle woorden in HOOFDLETTERS vervangen, foto in `public/assets/img/`
3. Beide adressen in `public/sitemap.xml` zetten (blok van `baby-en-kind` kopiëren)
4. Linken vanuit `voor-wie` en `osteopathie`, en indien nodig in menu of footer
5. `python3 scripts/schema.py` zet de structured data, daarna moet `python3 scripts/check.py` "Alles in orde" geven
6. Naar een branch pushen, testadres bekijken, dan pas naar `main`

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
