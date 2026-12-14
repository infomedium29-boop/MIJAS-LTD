"""Integrate curated owner-supplied photographs after tools/build.py generates pages.
Runs on every Cloudflare Pages build, so the gallery survives redeployments.
No external dependencies required. Photos/metadata in assets/images/radovi and tools/portfolio_manifest.json.
"""
from pathlib import Path
from collections import Counter
from html import escape
import json,re

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'tools/portfolio_manifest.json'
LABELS={
 'kupaonice':'Kupaonice i sanitarije',
 'grijanje':'Podno i zidno grijanje',
 'tehnicke-instalacije':'Kotlovnice i instalacije',
 'dizalice-topline':'Dizalice topline',
}

def a(value):return escape(str(value),quote=True)

def image(item,cls='',mode='thumb',priority=False):
 return f'<img class="{cls}" src="{a(item["thumb"] if mode=="thumb" else item["full"])}" alt="{a(item["alt"])}" width="{item["w"]}" height="{item["h"]}" loading="{"eager" if priority else "lazy"}" decoding="async">'

def tile(item):
 return f'''<a href="{a(item['full'])}" class="mijas-gallery__tile" data-category="{a(item['category'])}" data-full="{a(item['full'])}" data-alt="{a(item['alt'])}" aria-label="Pogledajte fotografiju: {a(item['alt'])}"><span class="mijas-gallery__visual">{image(item)}<span class="mijas-gallery__zoom" aria-hidden="true">↗</span></span><span class="mijas-gallery__tile-info"><span class="mijas-gallery__tile-category">{a(item['category_label'])}</span><span class="mijas-gallery__tile-desc">{a(item['alt'])}</span></span></a>'''

def portfolio_markup(items):
 counts=Counter(item['category'] for item in items)
 controls=''.join(f'<button class="mijas-gallery__filter" type="button" data-filter="{a(cat)}" aria-pressed="false">{a(LABELS[cat])}<span>{counts[cat]}</span></button>' for cat in LABELS)
 controls='<button class="mijas-gallery__filter" type="button" data-filter="sve" aria-pressed="true">Sve fotografije<span>'+str(len(items))+'</span></button>'+controls
 return f'''<section class="page-hero mijas-portfolio-hero"><div class="page-hero__geometry"></div><div class="container"><h1>Naši izvedeni radovi</h1><p>Stvarne fotografije izvedenih instalacija – od uređenja kupaonica do sustava grijanja, kotlovnica i dizalica topline.</p></div></section>
<section class="section mijas-gallery-section" id="radovi" data-mijas-gallery><div class="container">
<div class="mijas-gallery__intro"><div><span class="eyebrow eyebrow--dark">IZVEDENI RADOVI</span><h2>Detalji koji govore<br>o izvedbi.</h2></div><p>Odabrali smo {len(items)} fotografija stvarnih radova. Pregledajte dovršene kupaonice, podno i zidno grijanje te instalacije u tehničkim prostorijama.</p></div>
<div class="mijas-gallery__toolbar" id="gallery-toolbar" hidden><div class="mijas-gallery__filters" role="group" aria-label="Filtrirajte fotografije">{controls}</div><p class="mijas-gallery__count" id="gallery-count" role="status" aria-live="polite"></p></div>
<div class="mijas-gallery__grid">{''.join(tile(x) for x in items)}</div>
<div class="mijas-gallery__footer" id="gallery-footer" hidden><button type="button" class="btn btn--dark-outline" id="gallery-more">Prikaži još fotografija <span aria-hidden="true">↓</span></button></div>
</div></section>
<div class="mijas-gallery__lightbox" id="gallery-lightbox" role="dialog" aria-modal="true" aria-label="Pregled fotografija radova" hidden><div class="mijas-gallery__lightbox-top"><span class="mijas-gallery__lightbox-brand">MIJAS LTD <span>· NAŠI RADOVI</span></span><button type="button" class="mijas-gallery__lightbox-close" data-lightbox-close aria-label="Zatvori pregled fotografije">Zatvori <span aria-hidden="true">×</span></button></div><div class="mijas-gallery__lightbox-content"><button type="button" class="mijas-gallery__lightbox-arrow" data-lightbox-prev aria-label="Prethodna fotografija"><span aria-hidden="true">‹</span></button><figure class="mijas-gallery__lightbox-figure"><img src="" alt="" decoding="async"><figcaption><span class="mijas-gallery__lightbox-title"></span><span class="mijas-gallery__lightbox-counter" aria-live="polite"></span></figcaption></figure><button type="button" class="mijas-gallery__lightbox-arrow" data-lightbox-next aria-label="Sljedeća fotografija"><span aria-hidden="true">›</span></button></div></div>'''

def home_markup(items):
 features=[(43,'Kupaonice i sanitarije','kupaonice'),(55,'Podno grijanje','grijanje'),(75,'Kotlovnice i instalacije','tehnicke-instalacije'),(118,'Dizalice topline','dizalice-topline')]
 lookup={x['id']:x for x in items}
 cards=[]
 for id,title,cat in features:
  x=lookup[id]
  cards.append(f'''<a class="mijas-work-preview__card" href="/projekti/?kategorija={cat}"><span class="mijas-work-preview__image">{image(x)}<span aria-hidden="true" class="mijas-work-preview__arrow">↗</span></span><span class="mijas-work-preview__label">{a(title)}</span></a>''')
 return f'''<section class="section mijas-work-preview" aria-labelledby="home-portfolio-title"><div class="container"><div class="section-heading reveal"><div><span class="eyebrow eyebrow--dark">REFERENCE IZ PRAKSE</span><h2 id="home-portfolio-title">Naši stvarni radovi.</h2></div><div><p>Fotografije izvedenih zahvata – od kupaonica i podnog grijanja do tehničkih instalacija i dizalica topline.</p><a class="text-link" href="/projekti/">Pogledajte sve radove →</a></div></div><div class="mijas-work-preview__grid">{''.join(cards)}</div></div></section>'''

def service_gallery(slug,items):
 chosen={
  'vodoinstalacije':(6,23,26),
  'grijanje':(55,64,108,83),
  'dizalice-topline':(118,117),
  'servisi':(71,98,106),
  'montaza':(68,83,115),
  'sanitarne-instalacije':(43,27,33,48),
  'adaptacije-i-odrzavanje':(26,35,41),
 }
 if slug not in chosen:return ''
 lookup={x['id']:x for x in items}
 picks=[lookup[n] for n in chosen[slug]]
 cat={'vodoinstalacije':'kupaonice','grijanje':'grijanje','dizalice-topline':'dizalice-topline','servisi':'tehnicke-instalacije','montaza':'tehnicke-instalacije','sanitarne-instalacije':'kupaonice','adaptacije-i-odrzavanje':'kupaonice'}[slug]
 caption='Primjeri dovršenih instalacija i detalja izvedbe.'
 if slug=='servisi':caption='Prikaz instalacijske i grijaće opreme s kojom se susrećemo pri održavanju i servisiranju.'
 if slug=='dizalice-topline':caption='Fotografije vanjskih jedinica dizalica topline s izvedenih radova.'
 cards=''.join(f'<a href="/projekti/?kategorija={cat}" class="mijas-service-gallery__card">{image(x)}<span>{a(x["alt"])}</span></a>' for x in picks)
 return f'''<section class="section mijas-service-gallery" aria-label="Fotografije izvedenih radova"><div class="container"><div class="mijas-service-gallery__heading"><div><span class="eyebrow eyebrow--dark">IZ NAŠE PRAKSE</span><h2>Fotografije izvedenih radova</h2><p>{a(caption)}</p></div><a class="text-link" href="/projekti/?kategorija={cat}">Svi radovi iz kategorije →</a></div><div class="mijas-service-gallery__grid mijas-service-gallery__grid--{len(picks)}">{cards}</div></div></section>'''

def replace_first_img(body,item):
 # Existing body images come from build.py; replace only first image under main, not logo or header images.
 m=re.search(r'<main id="main">',body)
 if not m:return body
 start=m.end(); sub=body[start:]
 pat=r'<img\s+src="/assets/images/[^"]+"\s+alt="[^"]*"\s+loading="lazy"\s+width="\d+"\s+height="\d+"[^>]*>'
 found=re.search(pat,sub)
 if not found:return body
 return body[:start]+sub[:found.start()]+image(item,mode='full')+sub[found.end():]

def apply():
 items=json.loads(MANIFEST.read_text(encoding='utf-8'))
 assert len(items)>=90, 'Expected almost all selected original photographs'
 assert len({x['id'] for x in items})==len(items)
 for x in items:
  assert (ROOT/x['thumb'].lstrip('/')).exists()
  assert (ROOT/x['full'].lstrip('/')).exists()
 # Main portfolio, keeping generated header/nav, contact CTA, cookie/footer intact.
 path=ROOT/'projekti/index.html'; html=path.read_text(encoding='utf-8')
 html,count=re.subn(r'<main id="main">.*?(?=<section class="contact-cta">)', '<main id="main">'+portfolio_markup(items),html,count=1,flags=re.S)
 assert count==1,'Could not replace project page content'
 old='Primjeri vrsta vodovodnih, odvodnih i toplinskih instalacija za stanove, kuće i poslovne objekte. MIJAS LTD.'
 new='Stvarni izvedeni radovi MIJAS LTD: kupaonice, sanitarije, podno i zidno grijanje, kotlovnice i dizalice topline. Pogledajte 100 fotografija.'
 html=html.replace(old,a(new))
 html=html.replace('<title>Radovi | MIJAS LTD</title>','<title>Naši radovi – fotografije instalacija | MIJAS LTD</title>')
 html=html.replace('content="Radovi | MIJAS LTD"','content="Naši radovi – fotografije instalacija | MIJAS LTD"')
 path.write_text(html,encoding='utf-8')
 # Homepage: replace existing illustrative two-card section, while preserving all others.
 homepath=ROOT/'index.html';home=homepath.read_text(encoding='utf-8')
 home,count=re.subn(r'<section class="section featured-section">.*?</section>',home_markup(items),home,count=1,flags=re.S)
 assert count==1,'Could not replace home work teaser'
 # Show actual work in homepage about visual, too.
 home=re.sub(r'<img src="/assets/images/equipment\.avif" alt="[^"]*" loading="lazy" width="1100" height="966">',image(next(x for x in items if x['id']==75),mode='full'),home,count=1)
 homepath.write_text(home,encoding='utf-8')
 # Related service pages: add photographic strip before "Ostale usluge"; replace illustrative image.
 first_image={'vodoinstalacije':6,'grijanje':64,'dizalice-topline':118,'servisi':71,'montaza':68,'sanitarne-instalacije':43,'adaptacije-i-odrzavanje':26}
 lookup={x['id']:x for x in items}
 for slug in ['vodoinstalacije','grijanje','dizalice-topline','servisi','montaza','sanitarne-instalacije','adaptacije-i-odrzavanje']:
  p=ROOT/f'usluge/{slug}/index.html';content=p.read_text(encoding='utf-8')
  section=service_gallery(slug,items)
  marker='<section class="section services-section">'
  assert marker in content, 'Other services section missing '+slug
  content=content.replace(marker,section+marker,1)
  content=replace_first_img(content,lookup[first_image[slug]])
  p.write_text(content,encoding='utf-8')
 # About page: authentic technical detail rather than illustrative stock image.
 p=ROOT/'o-nama/index.html';text=p.read_text(encoding='utf-8');text=re.sub(r'<img src="/assets/images/pipework\.avif" alt="[^"]*" width="\d+" height="\d+">',image(lookup[65],mode='full'),text,count=1);p.write_text(text,encoding='utf-8')
 print(f'Integrated portfolio of {len(items)} owner photographs into projects, home, and 7 service pages.')

if __name__=='__main__':apply()
