from pathlib import Path
import re

path=Path('app/src/main/assets/home-article-index.txt')
rows=path.read_text(encoding='utf-8').splitlines()
pattern=re.compile(r'(?:[a-z0-9][a-z0-9_-]{0,31}:)?[a-z0-9][a-z0-9_-]{0,159}')
blocked=re.compile(r'(?:system|nav|admin|forum|component|theme|template|fragment|include|sandbox|random|deleted|css|html|module|tool):.*|scp-series(?:-[a-z0-9-]+)?|main|top-rated-pages(?:-[a-z0-9-]+)?|recent-changes|tag-search|search')
assert 1000<=len(rows)<=100000,len(rows)
assert len(rows)==len(set(rows)),'duplicate sitemap paths'
assert all(pattern.fullmatch(row) and not blocked.fullmatch(row) for row in rows)
assert {'scp-173','scp-cn-002'}<=set(rows)
assert sum(':' in row for row in rows)>100,'namespaced tale paths missing'
print(f'Home article index: {len(rows)} eligible public pages; unique and route-safe')
