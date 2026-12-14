# MIJAS LTD — integracija fotografija stvarnih radova
Datum: 14.12.2026.

## Sadržaj
- Integrirano **100** odabranih fotografija koje je dostavio vlasnik (iz izvornog ZIP-a od 118 JPG datoteka).
- Izvorni materijal ima 111 različitih datoteka nakon uklanjanja sedam identičnih duplikata; izostavljeno je još 11 ponavljajućih ili manje prikladnih kadrova.
- Odabrana galerija sadrži 45 fotografija kupaonica i sanitarija, 18 fotografija podnog i zidnog grijanja, 35 fotografija kotlovnica/tehničkih instalacija te dvije dizalice topline.
- Prethodne četiri ilustrativne kartice na /projekti/ zamijenjene su fotografijama stvarnih radova.
- Početna sada prikazuje četiri izdvojene skupine radova.
- Na sedam odgovarajućih podstranica usluga nalaze se povezane fotografije radova; nisu prikazane ilustrativne fotografije pod kategorijama bez odgovarajućeg potvrđenog materijala (npr. klimatizacija).
- Stranica O nama i fotografija uz uvod na početnoj također koriste materijal vlasnika.
- Izrađena je galerija s četiri filtra, učitavanjem po 18 fotografija, pregledom u punoj veličini, kontrolama tipkovnice (Esc, strelice), navigacijom prstom na mobitelu i lazy loadingom.

## Optimizacija
- Fotografije su u AVIF formatu, bez izvornog EXIF metapodatkovnog sadržaja.
- Dvije veličine po fotografiji: `assets/images/radovi/thumbs/` i `assets/images/radovi/full/`.
- Evidencija fotografija i opisa: `tools/portfolio_manifest.json`.
- Ugradnja je trajno dodana u `tools/integrate_portfolio.py`, a poziva je `tools/build.py` pri svakom budućem deployu. Time novogradnja stranica ne uklanja galeriju.

## Objavljivanje
- Prenesite **sadržaj** ovog projekta u postojeći GitHub repozitorij MIJAS LTD, uz očuvanje postojećeg Cloudflare Pages projekta i domene.
- Postojeća produkcijska build naredba ostaje `python3 tools/deploy.py`, a output `dist`.
- Produkcijska varijabla `PUBLIC_SITE_URL` treba ostati `https://mijas-ltd.hr`.
- Za ovu isporuku nije potrebno mijenjati DNS, e-mail postavke ili Cloudflare varijable.
- Zahtjev za poslovnom e-mail adresom i Web3Forms prijemnikom ostaje zaseban zadatak, nije mijenjan.
- Iako su fotografije dostavljene od vlasnika, prije objave treba potvrditi da je vlasnik odobrio javnu objavu fotografija interijera.

## Provjera
- `PUBLIC_SITE_URL=https://mijas-ltd.hr CF_PAGES_BRANCH=main python3 tools/deploy.py`
- `python3 tools/qa_static.py`
- `node --check assets/js/main.js` (ako je Node instaliran)
- U produkciji otvoriti `/projekti/` i provjeriti filtre, prikaz fotografija i prijelaz iz galerije na mobitelu.
