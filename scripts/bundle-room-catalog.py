from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from urllib.request import urlopen,Request
import json,re
from bs4 import BeautifulSoup

BASE='https://scp-wiki-cn.wikidot.com/'
HOST=urlsplit(BASE).hostname
rank=lambda k: 'top-rated-pages/page'+k+'_limit/1/all_range/-/'+k+'_range/others'
sources={'cn-original':('scp-series-cn-1-tales-edition','series'),'translated':('scp-series-1-tales-edition','series'),'featured':('featured-tale-archive','featured'),'top-all':('top-rated-pages','rank'),'top-scp':(rank('scp'),'rank'),'top-tale':(rank('tale'),'rank'),'top-goi':(rank('goiformat'),'rank'),'top-month':('top-rated-pages-this-month','rank')}

def collect(pair):
    key,(path,kind)=pair
    url=BASE+path
    with urlopen(Request(url,headers={'User-Agent':'SCiP Terminal public directory index'}),timeout=18) as response:
        assert urlsplit(response.url).hostname==HOST
        data=response.read(8_000_001)
    assert len(data)<=8_000_000
    root=BeautifulSoup(data,'html.parser').select_one('#page-content')
    assert root is not None,key
    for element in root.select('#toc,.pager,.page-tags,.footnotes-footer,script,style'): element.decompose()
    candidates=[]
    if kind=='rank':
        for tr in root.select('tr'):
            cols=tr.find_all('td',recursive=False)
            if len(cols)<3: continue
            score=re.sub(r'[\s,]+','',cols[1].get_text(strip=True))
            if re.fullmatch(r'[+-]?\d+',score): candidates.append((cols[0].select_one('a[href]'),int(score)))
    elif kind=='featured':
        for node in root.select('li,p,dt,td'):
            a=node.select_one('a[href]')
            if a is not None and (node.find_parent('ol') or re.search(r'作[者品]\s*[:：]|作者',node.get_text(' ',strip=True))):
                candidates.append((a,None))
        # Some versions render the entries as direct title links inside block elements.
        if len(candidates)<8:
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
        href=a.get('href','');target=urlsplit(urljoin(url,href));title=a.get_text(' ',strip=True)
        slug=target.path.strip('/')
        if not href or href.startswith('#') or target.hostname!=HOST or not title: continue
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,99}',slug): continue
        if slug in ('main','foundation-tales','foundation-tales-cn','featured-tale-archive') or slug.endswith('-tales-edition'): continue
        if kind=='series' and re.fullmatch(r'(?:scp|spc)-(?:cn-)?\d{1,5}(?:-[a-z0-9]+)?',slug): continue
        rows.setdefault(slug,[slug,title[:240],score])
    result=list(rows.values())
    if kind=='rank': result.sort(key=lambda row:-row[2])
    print(f'{key}: {len(result)} real entries',flush=True)
    return key,result

with ThreadPoolExecutor(max_workers=3) as pool:
    snapshot=dict(pool.map(collect,sources.items()))
for key,rows in snapshot.items():
    assert len(rows)>=8,(key,'upstream list unavailable')
for key in ('top-scp','top-tale','top-goi'):
    assert {row[0] for row in snapshot[key]} != {row[0] for row in snapshot['top-all']},(key,'upstream filter returned the overall list')
p=Path('index.html');s=p.read_text(encoding='utf-8');mark='<script id="room-catalog-data" type="application/json">{}</script>'
assert s.count(mark)==1
payload=json.dumps(snapshot,ensure_ascii=False,separators=(',',':')).replace('<','\u003c')
s=s.replace(mark,'',1);assert s.count('</head>')==1
p.write_text(s.replace('</head>',mark.replace('{}',payload)+'</head>'),encoding='utf-8')
