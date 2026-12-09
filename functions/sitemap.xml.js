/**
 * Cloudflare Pages sitemap endpoint.
 * IMPORTANT: Keep ROUTES in sync with all public generated index.html routes.
 * `python3 tools/qa_production.py dist` verifies route parity after build.
 */
const ROUTES = [
  '/',
  '/o-nama/',
  '/usluge/',
  '/usluge/vodoinstalacije/',
  '/usluge/grijanje/',
  '/usluge/dizalice-topline/',
  '/usluge/servisi/',
  '/usluge/montaza/',
  '/usluge/klimatizacija/',
  '/usluge/odvodnja/',
  '/usluge/sanitarne-instalacije/',
  '/usluge/adaptacije-i-odrzavanje/',
  '/projekti/',
  '/kontakt/',
  '/politika-privatnosti/',
  '/uvjeti-koristenja/',
];

export function onRequestGet({ request, env }) {
  // Use the canonical production origin whenever this is a production deployment.
  // On preview branches, fall back to their preview hostname (blocked from indexing).
  const configuredOrigin = (env?.PUBLIC_SITE_URL || '').trim().replace(/\/+$/, '');
  const base = /^https:\/\/[^/]+$/i.test(configuredOrigin)
    ? configuredOrigin
    : new URL(request.url).origin;
  const xml = '<?xml version="1.0" encoding="UTF-8"?>\n' +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ROUTES.map(path => `  <url><loc>${base}${path}</loc></url>`).join('\n') +
    '\n</urlset>\n';
  return new Response(xml, {
    headers: {
      'Content-Type': 'application/xml; charset=utf-8',
      'Cache-Control': 'public, max-age=300',
    },
  });
}
