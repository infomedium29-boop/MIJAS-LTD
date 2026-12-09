# MIJAS LTD – završna SEO dorada (9. prosinca 2026.)

## Ispravljeno

- Cloudflare Pages funkcija `functions/sitemap.xml.js` sada sadrži svih 16 javnih URL-ova. Prethodna verzija slala je 13 URL-ova jer je u funkciji nedostajalo `/usluge/dizalice-topline/`, `/usluge/servisi/` i `/usluge/montaza/`.
- Službeni URL za indeksiranje je `https://mijas-ltd.hr` (bez `www`).
- Generirani statički `sitemap.xml`, robots.txt, canonical i OG URL-ovi usklađeni su sa službenom domenom.
- Produkcijski build automatski provjerava rute sitemapa, naslove i meta-opise, canonical, `og:url`, `noindex` te robots.txt. Neće se uspješno objaviti ako sitemap nije usklađen.
- Preview branch sada uvijek stvara `Disallow: /` i `X-Robots-Tag: noindex, nofollow`; neće nenamjerno preuzeti produkcijske SEO postavke.
- Dizajn, logotip, intro (0,8 s) i ostale funkcije nisu mijenjani.

## Objavljivanje

1. Ažurirati **postojeći** GitHub repozitorij `infomedium29-boop/MIJAS-LTD` sadržajem ovog ZIP-a. Datoteke postaviti u korijen repozitorija, ne unutar dodatne mape.
2. Cloudflare Pages: Build command `python3 tools/deploy.py`; output directory `dist`; environment variable `PUBLIC_SITE_URL=https://mijas-ltd.hr` u Production; produkcijska grana `main`.
3. Pričekati uspješan novi deployment i otvoriti `https://mijas-ltd.hr/sitemap.xml`. Provjeriti da se vide nove tri usluge i ukupno 16 URL-ova.
4. U Google Search Console otvoriti Sitemaps i provjeriti da je ponovna obrada uspješna i broj otkrivenih stranica ažuriran. Googleova obrada ne mora biti trenutačna.

## Dodatne obaveze prije potpune predaje

- **Kontaktni obrazac:** serverless funkcija `functions/api/contact.js` zahtijeva valjani Cloudflare secret `WEB3FORMS_ACCESS_KEY` i probni upit. Iz pregledanog ZIP-a nije moguće potvrditi da je ključ konfiguriran u Cloudflareu. Bez ključa funkcija vraća 503.
- **Google Analytics 4:** trenutno je isključen u `assets/js/config.js`. Ako se želi, potrebno je postaviti GA4 ID i provjeriti privole.
- Za sadržaj o servisima i montaži ostaju potrebne potvrde stvarnog opsega usluga; fotografije radova nisu potvrđene reference tvrtke.
- Provjeriti stranice u pregledniku i valjanost kontaktnih podataka na službenoj domeni.
