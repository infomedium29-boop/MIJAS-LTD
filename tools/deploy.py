"""Cloudflare Pages build entry point: python3 tools/deploy.py
Set PUBLIC_SITE_URL in Cloudflare Pages *production* environment after approval.
Set PRODUCTION_BRANCH if main is not the release branch.
"""
import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(*args):subprocess.run([sys.executable,*args],cwd=ROOT,check=True)
run('tools/build.py')
url=os.environ.get('PUBLIC_SITE_URL','').strip()
branch=os.environ.get('CF_PAGES_BRANCH','').strip()
prod=os.environ.get('PRODUCTION_BRANCH','main').strip()
if url and branch==prod:
 run('tools/prepare_production.py',url)
else:
 # Always reset preview/branch deploys to noindex, even if the repository
 # contains production-generated _headers or robots.txt from a prior build.
 headers_path = ROOT / '_headers'
 headers = headers_path.read_text(encoding='utf-8') if headers_path.exists() else '/*\n'
 if 'X-Robots-Tag: noindex' not in headers:
  headers = headers.replace('/*\n', '/*\n  X-Robots-Tag: noindex, nofollow\n', 1)
 headers_path.write_text(headers,encoding='utf-8')
 (ROOT/'robots.txt').write_text('User-agent: *\nDisallow: /\n',encoding='utf-8')
 (ROOT/'sitemap.xml').unlink(missing_ok=True)
 print('DEMO / preview: robots.txt and X-Robots-Tag explicitly block search indexing.')
run('tools/publish.py')
if url and branch==prod:
 run('tools/qa_production.py','dist',url)
