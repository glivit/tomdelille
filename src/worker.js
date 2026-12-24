// Cloudflare Worker voor tomdelille.be
// - www.tomdelille.be -> tomdelille.be, http -> https
// - POST /api/contact -> mail naar de praktijk (Cloudflare Email Sending)
// - al de rest: statische bestanden uit /public

const DOMAIN = 'tomdelille.be';
const MAIL_TO = 'delille.tom@gmail.com';
const MAIL_FROM = { email: 'website@tomdelille.be', name: 'Website Tom De Lille' };

const MESSAGES = {
  nl: {
    required: 'Naam en telefoon zijn verplicht.',
    failed: 'De verzending is mislukt.',
  },
  fr: {
    required: 'Le nom et le téléphone sont obligatoires.',
    failed: "L'envoi a échoué.",
  },
};

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.hostname === `www.${DOMAIN}`) {
      url.hostname = DOMAIN;
      url.protocol = 'https:';
      return Response.redirect(url.toString(), 301);
    }

    // Altijd https op het echte domein
    if (url.hostname === DOMAIN && url.protocol === 'http:') {
      url.protocol = 'https:';
      return Response.redirect(url.toString(), 301);
    }

    if (url.pathname === '/api/contact') {
      if (request.method !== 'POST') {
        return new Response('Method not allowed', { status: 405, headers: { Allow: 'POST' } });
      }
      return handleContact(request, env, url);
    }

    const response = await env.ASSETS.fetch(request);
    if (url.hostname === DOMAIN) return response;

    // Testadres (workers.dev): niet laten indexeren door Google
    const copy = new Response(response.body, response);
    copy.headers.set('X-Robots-Tag', 'noindex');
    return copy;
  },
};

async function handleContact(request, env, url) {
  let text = MESSAGES.nl;
  try {
    const origin = request.headers.get('Origin');
    if (origin && origin !== url.origin) return reply(403, text.failed);

    const data = await request.formData();
    const field = (name, max) => String(data.get(name) ?? '').trim().slice(0, max);
    const oneLine = (value) => value.replace(/\s+/g, ' ');

    if (field('lang', 2) === 'fr') text = MESSAGES.fr;

    // Verborgen veld: enkel bots vullen dit in
    if (field('hp_check', 100)) return reply(200);

    const naam = oneLine(field('naam', 120));
    const telefoon = oneLine(field('telefoon', 40));
    const email = field('email', 200);
    const bericht = field('bericht', 5000);
    if (!naam || !telefoon) return reply(400, text.required);

    const message = {
      to: MAIL_TO,
      from: MAIL_FROM,
      subject: `Afspraakaanvraag via website: ${naam}`,
      text: [
        `Naam: ${naam}`,
        `Telefoon: ${telefoon}`,
        `E-mail: ${email || '(niet ingevuld)'}`,
        `Taal: ${text === MESSAGES.fr ? 'Frans' : 'Nederlands'}`,
        '',
        'Bericht:',
        bericht || '(geen bericht)',
      ].join('\n'),
    };
    if (/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/.test(email)) message.replyTo = email;

    await env.EMAIL.send(message);
    return reply(200);
  } catch (err) {
    // Geen formulierinhoud loggen, dat kan medische informatie zijn
    console.error('contactformulier', err?.code ?? err?.name);
    return reply(502, text.failed);
  }
}

function reply(status, error) {
  return Response.json(error ? { ok: false, error } : { ok: true }, {
    status,
    headers: { 'Cache-Control': 'no-store' },
  });
}
