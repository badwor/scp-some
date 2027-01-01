from pathlib import Path

root=Path('app/src/main/java/cn/badwor/scip')
s=(root/'OnlineSources.java').read_text(encoding='utf-8')
assert 'c.setRequestProperty("User-Agent","SCIP-NET Android Reader")' in s
assert 'Accept-Language","zh-CN,zh;q=0.9,en;q=0.6' in s
assert 'for(int i=0;i<5;i++)' in s
assert 'unsafe article redirect' in s and 'redirect without location' in s
assert 'Article request failed:' in s
assert 'UnknownHostException' in s and 'SSLException' in s
assert 'detail.matches("HTTP [0-9]{3}")' in s and '正文请求/解析失败（' in s
components=(root/'ReaderComponents.java').read_text(encoding='utf-8')
assert ':scope' not in components,'Unsupported jsoup :scope selector returned'
assert 'childClass(' in components and 'convertCollapsibles(detail)' in components
main=(root/'MainActivity.java').read_text(encoding='utf-8')
assert main.count('OnlineSources.article(url)')==1
assert 'private void recordArticleFailure(String stage,String detail)' in main
assert 'recordArticleFailure("article fetch / render",text)' in main
assert 'OperationLog.warn("reader.load_failed"' in main
print('Reader diagnostics: jsoup-compatible components, request errors, and operation-log recording verified')
