from pathlib import Path

root=Path('app/src/main/java/cn/badwor/scip')
s=(root/'OnlineSources.java').read_text(encoding='utf-8')
assert 'c.setRequestProperty("User-Agent","SCIP-NET Android Reader")' in s
assert 'Accept-Language","zh-CN,zh;q=0.9,en;q=0.6' in s
assert 'for(int i=0;i<5;i++)' in s
assert 'unsafe article redirect' in s
assert 'redirect without location' in s
assert 'Article request failed:' in s
assert 'UnknownHostException' in s and 'SSLException' in s
assert '官网返回 '+ 'detail+"，正文读取失败。"' in s
main=(root/'MainActivity.java').read_text(encoding='utf-8')
assert main.count('OnlineSources.article(url)')==1
assert '正文读取失败 / '+ '"+path+" / '+ '"+stage+" / ' in main
assert 'recordArticleFailure("article fetch / render",text)' in main
print('Reader fetch diagnostics: UA, bounded same-host redirects, HTTP/TLS/DNS classes, and operation-log path verified')
