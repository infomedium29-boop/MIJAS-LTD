"""Checks production SEO route coverage and metadata for MIJAS LTD.

Usage: python3 tools/qa_production.py dist [https://mijas-ltd.hr]
Run after PUBLIC_SITE_URL=https://mijas-ltd.hr CF_PAGES_BRANCH=main python3 tools/deploy.py
"""
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / (sys.argv[1] if len(sys.argv)>1 else 'dist')
ORIGIN = (sys.argv[2] if len(sys.argv)>2 else 'https://mijas-ltd.hr').rstrip('/')
errors = []

def check(ok, msg):
    if not ok: errors.append(msg)

class Meta(HTMLParser):
    def __init__(self):
        super().__init__();self.title='';self.in_title=False;self.desc=None;self.canonical=None;self.og_url=None;self.og_img=None;self.noindex=False;self.h1_count=0;self.html_lang=None
    def handle_starttag(self, name, attrs):
        a=dict(attrs)
        if name=='html': self.html_lang=a.get('lang')
        if name=='title': self.in_title=True
        if name=='h1': self.h1_count+=1
        if name=='link' and a.get('rel')=='canonical': self.canonical=a.get('href')
        if name=='meta':
            v=a.get('content','')
            if a.get('name')=='description': self.desc=v
            if a.get('name','').lower() in ('robots','googlebot') and 'noindex' in v.lower(): self.noindex=True
            if a.get('property')=='og:url': self.og_url=v
            if a.get('property')=='og:image': self.og_img=v
    def handle_endtag(self,name):
        if name=='title': self.in_title=False
    def handle_data(self,data):
        if self.in_title: self.title+=data

check(BUILD.exists(), f'Build output directory not found: {BUILD}')
pages={}
for f in BUILD.rglob('index.html'):
    rel=f.relative_to(BUILD)
    if rel.parts[0]=='404': continue
    path='/' if len(rel.parts)==1 else '/'+ '/'.join(rel.parts[:-1])+'/'
    pages[path]=f
check(len(pages)>=16,f'Expected at least 16 public pages; found {len(pages)}')
check(all((BUILD/p).exists() for p in ['404.html','robots.txt','sitemap.xml','_headers']), 'Missing a core build file')

sitemappath=BUILD/'sitemap.xml'
if sitemappath.exists():
    tree=ET.parse(sitemappath)
    listed=[e.text for e in tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    expected={ORIGIN+p for p in pages}
    check(set(listed)==expected,f'Static sitemap mismatch. Missing: {sorted(expected-set(listed))}; Unexpected: {sorted(set(listed)-expected)}')
    check(len(listed)==len(set(listed)),'Duplicate static sitemap URL')

# Cloudflare Pages Functions takes priority over /dist/sitemap.xml: verify function's route list!
function=ROOT/'functions/sitemap.xml.js'
check(function.exists(),'Cloudflare Pages sitemap function missing')
if function.exists():
    js=function.read_text(encoding='utf-8')
    match=re.search(r'const ROUTES\s*=\s*\[(.*?)\];',js,re.S)
    if not match:
        errors.append('Could not parse ROUTES from Cloudflare sitemap function')
    else:
        routes=re.findall(r"'(/[^']*)'", match.group(1))
        check(set(routes)==set(pages),f'Dynamic sitemap mismatch. Missing: {sorted(set(pages)-set(routes))}; Unexpected: {sorted(set(routes)-set(pages))}')
        check(len(routes)==len(set(routes)),'Duplicate Cloudflare Function sitemap route')
    check('PUBLIC_SITE_URL' in js,'Cloudflare sitemap function does not honor production origin')

headers=(BUILD/'_headers').read_text(encoding='utf-8') if (BUILD/'_headers').exists() else ''
check('noindex' not in headers.lower(),'Production _headers includes noindex')
robots=(BUILD/'robots.txt').read_text(encoding='utf-8') if (BUILD/'robots.txt').exists() else ''
check('Allow: /' in robots and 'Disallow: /' not in robots,'Production robots.txt blocks crawling')
check(f'Sitemap: {ORIGIN}/sitemap.xml' in robots,'Production robots sitemap URL wrong')

titles=[]; descriptions=[]
for path,f in sorted(pages.items()):
    doc=Meta();doc.feed(f.read_text(encoding='utf-8'))
    titles.append(doc.title);descriptions.append(doc.desc)
    check(doc.canonical==ORIGIN+path,f'{path}: wrong canonical {doc.canonical}')
    check(doc.og_url==ORIGIN+path,f'{path}: wrong OG URL {doc.og_url}')
    check(doc.og_img is not None and doc.og_img.startswith(ORIGIN+'/assets/images/'),f'{path}: wrong OG image {doc.og_img}')
    check(doc.desc is not None and len(doc.desc)>45,f'{path}: missing/short SEO description')
    check(bool(doc.title),f'{path}: missing page title')
    check(doc.h1_count==1,f'{path}: expected one h1, got {doc.h1_count}')
    check(doc.html_lang=='hr',f'{path}: missing hr language declaration')
    check(not doc.noindex,f'{path}: noindex meta detected')
check(len(titles)==len(set(titles)),'Duplicate SEO titles')
check(len(descriptions)==len(set(descriptions)),'Duplicate SEO descriptions')

print(f'Production SEO QA: {len(pages)} public pages, {len(errors)} error(s).')
for e in errors: print('ERROR:',e)
if errors: sys.exit(1)
print('PASS: all production canonical/OG meta URLs, robots, sitemap XML, Cloudflare sitemap function, unique titles/descriptions, h1, and noindex checks.')
