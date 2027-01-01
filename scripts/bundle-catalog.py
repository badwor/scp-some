"""Build-time snapshot of public catalog metadata, not article bodies."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen, Request, HTTPRedirectHandler, build_opener
from urllib.parse import urljoin, urlsplit
import json, re, time
from bs4 import BeautifulSoup

ORIGIN='https://scp-wiki-cn.wikidot.com/'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def collect(key):
    url=ORIGIN+key
    try:
        with build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':'SCiP-Terminal catalog build / 0.9.21','Accept':'text/html'}),timeout=12) as response:
            html=response.read(3_000_001)
        if len(html)>3_000_000: raise ValueError('index exceeds size limit')
        root=BeautifulSoup(html,'html.parser').select_one('#page-content')
        if root is None: raise ValueError('no project content')
        main=key.startswith('scp-series')
        cn='-cn' in key
        volume=int(re.search(r'-(\d+)$',key)[1]) if re.search(r'-(\d+)$',key) else 1
        rows={}
        for li in root.select('li'):
            a=li.select_one('a[href]')
            if not a or a.find_parent('li') is not li or 'newpage' in a.get('class',[]): continue
            target=urlsplit(urljoin(url,a['href']))
            if target.netloc != 'scp-wiki-cn.wikidot.com' or target.scheme not in ('https','http'): continue
            slug=target.path.lstrip('/')
            if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,99}',slug): continue
            title=li.get_text(' ',strip=True)[:240]
            if re.search(r'\[\s*(?:未翻[译譯]|文[档檔]编辑中|禁止访问|暂无条目|ACCESS DENIED)\s*\]',title,re.I): continue
            if main:
                m=re.match(r'scp-(cn-)?(\d{1,5})(?:$|-)',slug)
                if not m or bool(m[1])!=cn: continue
                n=int(m[2]); low=max(1,(volume-1)*1000)
                if not low<=n<volume*1000: continue
            else:
                if not re.search(r'-(?:j|ex)(?:-|$)',slug) and not re.search(r'^SCP[- ]',a.get_text(strip=True),re.I): continue
                if slug in ('scp-ex','scp-ex-cn','joke-scps','joke-scps-cn') or slug.endswith('-tales-edition'): continue
                n=0
            rows[slug]={'slug':slug,'title':title,'n':n}
        if not rows: raise ValueError('no usable catalog entries')
        print(f'{key}: {len(rows)}',flush=True)
        return key, {'rows':list(rows.values()),'source':url,'updatedAt':int(time.time()*1000)}
    except Exception as exc:
        print(f'{key}: unavailable ({exc})',flush=True)
        return key,None

keys=[prefix+('' if n==1 else f'-{n}') for prefix,count in [('scp-series',10),('scp-series-cn',5)] for n in range(1,count+1)] + ['joke-scps','joke-scps-cn','scp-ex','scp-ex-cn']
with ThreadPoolExecutor(max_workers=3) as pool:
    snapshots={key:value for key,value in pool.map(collect,keys) if value}
for key,slug in [('scp-series','scp-049'),('scp-series-2','scp-1000'),('scp-series-cn','scp-cn-002')]:
    if not any(row['slug']==slug for row in snapshots.get(key,{}).get('rows',[])):
        raise SystemExit(f'Catalog verification failed: {key}/{slug}')
path=Path('app/src/main/assets/catalog.html')
marker='<script id="bundled-catalog" type="application/json">{}</script>'
text=path.read_text(encoding='utf-8')
assert text.count(marker)==1
payload=json.dumps(snapshots,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
path.write_text(text.replace(marker,marker.replace('{}',payload)),encoding='utf-8')

# Reuse the project snapshots; do not make a new network request per search.
search_rows = {}
for key, snapshot in snapshots.items():
    category = ('搞笑 SCP' if key.startswith('joke-scps') else '已解明' if key.startswith('scp-ex')
                else '中文分部' if key.startswith('scp-series-cn') else '原站项目')
    for row in snapshot['rows']:
        search_rows[row['slug']] = [row['slug'], row['title'], category]
Path('app/src/main/assets/global-project-index.json').write_text(
    json.dumps(list(search_rows.values()),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
