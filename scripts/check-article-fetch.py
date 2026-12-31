from pathlib import Path
import re

root=Path('app/src/main/java/cn/badwor/scip')
s=(root/'OnlineSources.java').read_text(encoding='utf-8')
assert 'c.setRequestProperty("User-Agent","SCIP-NET Android Reader")' in s
assert 'Accept-Language","zh-CN,zh;q=0.9,en;q=0.6' in s
assert 'for(int i=0;i<5;i++)' in s
assert 'unsafe article redirect' in s
assert 'redirect without location' in s
assert 'Article request failed:' in s
assert '官网暂时返回 '+ '"+detail+' in s
assert (root/'MainActivity.java').read_text(encoding='utf-8').count('OnlineSources.article(url)')==1
print('Reader fetch: identified requests, bounded safe redirects, and actionable HTTP status verified')
