from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from urllib.request import urlopen,Request
import json,re
from bs4 import BeautifulSoup

BASE='https://scp-wiki-cn.wikidot.com/'
rank=lambda k: 'top-rated-pages/page'+k+'_limit/1/all_range/-/'+k+'_range/others'
sources={'cn-original':('tales-by-genre','genre'),'translated':('tales-by-page-name','translation'),'featured':('featured-tale-archive','featured'),'top-all':('top-rated-pages','rank'),'top-scp':(rank('scp'),'rank'),'top-tale':(rank('tale'),'rank'),'top-goi':(rank('goiformat'),'rank'),'top-month':('top-rated-pages-this-month','rank')}

def read(path):
    url=BASE+path
    with urlopen(Request(url,headers={'User-Agent':'SCiP Terminal public directory index'}),timeout=15) as r:
        assert urlsplit(r.url).hostname==urlsplit(BASE).hostname
        data=r.read(8_000_001)
    assert len(data)<=8_000_000
    root=BeautifulSoup(data,'html.parser').select_one('#page-content')
    if root is None: raise ValueError('missing page content')
    for element in root.select('#toc,.pager,.page-tags,.footnotes-footer,script,style'):element.decompose()
    return root

def collect(pair):
    key,(path,kind)=pair
    try:
        root=read(path)
        if kind in ('rank','genre'):
            candidates=[]
            for tr in root.select('tr'):
                cols=tr.find_all('td',recursive=False)
                if len(cols)<3:continue
                a=cols[0].select_one('a[href]');score=cols[1].get_text(strip=True).replace(',','')
                if not a or not re.fullmatch(r'[+-]?\d+',score):continue
                if kind=='genre' and (len(cols)<4 or '原创' not in cols[-1].get_text(' ',strip=True)):continue
                candidates.append((a,int(score) if kind=='rank' else None))
        elif kind=='featured':
            candidates=[(node.select_one('a[href]'),None) for node in root.select('ol > li')]
        else:
            candidates=[(node.select_one('a[href]'),None) for node in root.select('li')]
            if len(candidates)<8:candidates=[(a,None) for a in root.select('.list-pages-box a[href],table td:first-child a[href]')]
        rows={}
        for a,score in candidates:
            if a is None or 'newpage' in a.get('class',[]):continue
            href=a.get('href','');target=urlsplit(urljoin(BASE+path,href));title=a.get_text(' ',strip=True)
            slug=target.path.strip('/')
            if not href or href.startswith('#') or target.hostname!=urlsplit(BASE).hostname or not title:continue
            if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,99}',slug) or slug in ('tales-by-page-name','foundation-tales','foundation-tales-cn','featured-tale-archive','tales-by-genre','main'):continue
            rows.setdefault(slug,[slug,title[:240],score])
        result=list(rows.values())
        if kind=='rank':result.sort(key=lambda row:-row[2])
        print(f'{key}: {len(result)} real entries',flush=True)
        return key,result
    except Exception as exc:
        print(f'{key}: unavailable ({exc})',flush=True)
        return key,[]

with ThreadPoolExecutor(max_workers=3) as pool:
    snapshot=dict(pool.map(collect,sources.items()))
if not snapshot['cn-original']:
    snapshot['cn-original']=[[slug,title,None] for slug,title,_ in snapshot['top-tale']]
for key in ('cn-original','featured','top-all','top-scp','top-tale','top-goi','top-month'):
    assert len(snapshot[key])>=8, (key,'upstream list unavailable')
p=Path('index.html');s=p.read_text(encoding='utf-8');mark='<script id="room-catalog-data" type="application/json">{}</script>'
assert s.count(mark)==1
p.write_text(s.replace(mark,mark.replace('{}',json.dumps(snapshot,ensure_ascii=False,separators=(',',':')).replace('<','\u003c'))),encoding='utf-8')
