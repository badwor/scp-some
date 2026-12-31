"""Bundle eligible URL paths from every public page sitemap, never article text."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from urllib.request import Request, build_opener, HTTPRedirectHandler
import xml.etree.ElementTree as ET

BASE = 'https://scp-wiki-cn.wikidot.com/'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
PAGE = re.compile(r'sitemap_page_[1-9][0-9]*\.xml')
PATH = re.compile(r'(?:[a-z0-9][a-z0-9_-]{0,31}:)?[a-z0-9][a-z0-9_-]{0,159}')
UTILITY = re.compile(r'(?:system|nav|admin|forum|component|theme|template|fragment|include|sandbox|random|deleted|css|html|module|tool):.*|scp-series(?:-[a-z0-9-]+)?|main|top-rated-pages(?:-[a-z0-9-]+)?|recent-changes|tag-search|search')

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def load(url, root):
    req = Request(url, headers={'User-Agent': 'SCIP-NET public page index', 'Accept': 'application/xml,text/xml'})
    with build_opener(NoRedirect()).open(req, timeout=20) as response:
        data = response.read(4_000_001)
    if len(data) > 4_000_000 or b'<!DOCTYPE' in data.upper():
        raise ValueError('invalid sitemap size or document type')
    xml = ET.fromstring(data)
    if xml.tag != NS + root:
        raise ValueError('unexpected sitemap format')
    return [node.text.strip() for node in xml.findall(f'./{NS}*/{NS}loc') if node.text]

def paths(urls):
    return {p for url in urls if url.startswith(BASE) for p in [url[len(BASE):]] if PATH.fullmatch(p) and not UTILITY.fullmatch(p)}

def build():
    indexes = sorted({u for u in load(BASE+'sitemap.xml', 'sitemapindex') if u.startswith(BASE) and PAGE.fullmatch(u[len(BASE):])})
    if not 1 <= len(indexes) <= 40:
        raise ValueError('public page sitemaps missing or unexpectedly numerous')
    with ThreadPoolExecutor(max_workers=3) as pool:
        batches = list(pool.map(lambda url: paths(load(url, 'urlset')), indexes))
    if any(not batch for batch in batches):
        raise ValueError('empty public page sitemap')
    merged = set().union(*batches)
    if len(merged) < 1000 or not {'scp-173', 'scp-cn-002'} <= merged:
        raise ValueError('site-wide candidate index incomplete')
    Path('app/src/main/assets/home-article-index.txt').write_text(chr(10).join(sorted(merged))+chr(10), encoding='utf-8')
    print(f'Home index: {len(merged)} candidate paths from {len(indexes)} official page sitemaps', flush=True)

if __name__ == '__main__':
    build()
