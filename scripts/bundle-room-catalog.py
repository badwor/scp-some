from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from urllib.request import urlopen,Request
import json,re
from bs4 import BeautifulSoup

BASE='https://scp-wiki-cn.wikidot.com/'
HOST=urlsplit(BASE).hostname
SLUG=re.compile(r'[a-z0-9][a-z0-9-]{0,99}')
rank=lambda k: 'top-rated-pages/page'+k+'_limit/1/all_range/-/'+k+'_range/others'
sources={'cn-original':('scp-series-cn-1-tales-edition','series'),'translated':('scp-series-1-tales-edition','series'),'featured':('featured-tale-archive','featured'),'top-all':('top-rated-pages','rank'),'top-scp':(rank('scp'),'rank'),'top-tale':(rank('tale'),'rank'),'top-goi':(rank('goiformat'),'rank')}

def official(url):
    u=urlsplit(url)
    return u.scheme in ('https','http') and u.netloc==HOST

def read(path):
    url=urljoin(BASE,path)
    assert official(url)
    with urlopen(Request(url,headers={'User-Agent':'SCiP Terminal public directory index'}),timeout=18) as response:
        assert official(response.url)
        data=response.read(8_000_001)
    assert len(data)<=8_000_000
    root=BeautifulSoup(data,'html.parser').select_one('#page-content')
    if root is None: raise ValueError('missing page content: '+path)
    for e in root.select('#toc,.pager,.page-tags,.footnotes-footer,script,style'): e.decompose()
    return url,root

def parse(url,root,kind,key):
    candidates=[]
    if kind=='rank':
        for tr in root.select('tr'):
            cols=tr.find_all('td',recursive=False)
            if len(cols)<3: continue
            score=re.sub(r'[\s,]+','',cols[1].get_text(strip=True))
            if re.fullmatch(r'[+-]?\d+',score): candidates.append((cols[0].select_one('a[href]'),int(score)))
    elif kind=='featured':
        candidates=[(a,None) for a in root.select('a[href]') if a.get_text(strip=True)]
    else:
        for li in root.select('li li'):
            a=li.select_one('a[href]')
            if a and a.find_parent('li') is li:
                if key=='translated' and re.search(r'\bCN\b',li.get_text(' ',strip=True),re.I): continue
                if key=='cn-original' and re.search(r'\b(?:EN|JP|RU|KO|FR|PL|ES|DE)\b',li.get_text(' ',strip=True),re.I): continue
                candidates.append((a,None))
    rows={}
    for a,score in candidates:
        if a is None or 'newpage' in a.get('class',[]): continue
        href=a.get('href','');target=urljoin(url,href);title=a.get_text(' ',strip=True);slug=urlsplit(target).path.strip('/')
        if not href or href.startswith('#') or not official(target) or not title or not SLUG.fullmatch(slug): continue
        if slug in ('main','foundation-tales','foundation-tales-cn','featured-tale-archive','tales-by-genre','tales-by-page-name') or slug.endswith('-tales-edition'): continue
        if kind=='series' and re.fullmatch(r'(?:scp|spc)-(?:cn-)?\d{1,5}(?:-[a-z0-9]+)?',slug): continue
        rows.setdefault(slug,[slug,title[:240],score])
    result=list(rows.values())
    if kind=='rank': result.sort(key=lambda row:-row[2])
    print(f'{key}: {len(result)} entries',flush=True)
    return result

def collect(pair):
    key,(path,kind)=pair
    url,root=read(path)
    result=parse(url,root,kind,key)
    assert len(result)>=8,(key,'upstream list unavailable')
    return key,result

with ThreadPoolExecutor(max_workers=3) as pool:
    snapshot=dict(pool.map(collect,sources.items()))
for key in ('top-scp','top-tale','top-goi'):
    assert {r[0] for r in snapshot[key]}!={r[0] for r in snapshot['top-all']},(key,'upstream filter returned overall list')
snapshot['top-month']=[]
try:
    url,root=read('top-rated-pages')
    for a in root.select('a[href]'):
        if '本月最高评分' not in a.get_text(' ',strip=True): continue
        target=urljoin(url,a['href'])
        if not official(target) or target==url: continue
        monthly=parse(*read(target),'rank','top-month')
        if {r[0] for r in monthly}!={r[0] for r in snapshot['top-all']}: snapshot['top-month']=monthly
        break
except Exception as exc:
    print(f'Optional month ranking unavailable: {exc}',flush=True)

p=Path('index.html');s=p.read_text(encoding='utf-8');mark='<script id="room-catalog-data" type="application/json">{}</script>'
assert s.count(mark)==1
payload=json.dumps(snapshot,ensure_ascii=False,separators=(',',':')).replace('<','\u003c')
s=s.replace(mark,'',1);assert s.count('</head>')==1
p.write_text(s.replace('</head>',mark.replace('{}',payload)+'</head>'),encoding='utf-8')
# Keep the main catalogs release-blocking, but never fabricate an optional monthly list.
workflow=Path('.github/workflows/android-signed.yml')
s=workflow.read_text(encoding='utf-8');old='assert len(rooms)==8 and all(len(rows)>=8 for rows in rooms.values())'
assert s.count(old)==1
workflow.write_text(s.replace(old,"assert len(rooms)==8 and all(len(rows)>=8 for key,rows in rooms.items() if key!='top-month')"),encoding='utf-8')
