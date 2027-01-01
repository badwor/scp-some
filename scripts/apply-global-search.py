from pathlib import Path


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')

h = Path('index.html')
edit(h, '<button data-page="my-archives">', '<button data-page="global-search">全局搜索</button><button data-page="my-archives">')
edit(h, '<section class="page" id="my-archives" hidden', '''<section class="page" id="global-search" hidden aria-labelledby="search-heading">
<button class="plain back" type="button">← 返回首页</button>
<h2 id="search-heading">全局搜索</h2>
<form id="global-search-form" role="search"><input id="global-search-query" type="search" placeholder="编号、标题或分类" aria-label="编号、标题或分类" maxlength="100" autocomplete="off" enterkeyhint="search"><button type="submit">搜索</button></form>
<div id="global-search-filters" role="group" aria-label="档案分类">
<button type="button" data-scope="all" aria-pressed="true">全部</button><button type="button" data-scope="project" aria-pressed="false">项目</button><button type="button" data-scope="story" aria-pressed="false">故事</button><button type="button" data-scope="lore" aria-pressed="false">背景设定</button>
</div>
<small id="global-search-status" role="status">搜索目录索引，不搜索正文。</small>
<div id="global-search-results"></div><button type="button" id="global-search-more" class="plain" hidden>加载更多 ↓</button>
</section><section class="page" id="my-archives" hidden''')
edit(h, '</head>', '''<style>
#global-search-form,#global-search-filters{display:flex;gap:7px;margin:0 0 12px}
#global-search-form input{flex:1;min-width:0}#global-search-form button,#global-search-filters button{width:auto;text-align:center;white-space:nowrap}
#global-search-filters{flex-wrap:wrap}#global-search-filters button{flex:1;padding:6px}#global-search-filters [aria-pressed=true]{color:var(--bg);background:var(--ink)}
#global-search-results{display:grid;gap:8px;margin:10px 0}#global-search-results button{overflow-wrap:anywhere;background:var(--panel);border-inline-start:3px solid var(--ink)}#global-search-results small{display:block;margin-top:4px}
</style></head>''')
edit(h, "archives=kind==='my-archives',splash=home||profile||settings||about||archives,", "archives=kind==='my-archives',search=kind==='global-search',splash=home||profile||settings||about||archives||search,")
edit(h, "archives?'MY ARCHIVES':'SCP CODE'", "archives?'MY ARCHIVES':search?'SEARCH':'SCP CODE'")
edit(h, " if(archives)$('caption').textContent='我的档案 / LOCAL RECORDS';", " if(archives)$('caption').textContent='我的档案 / LOCAL RECORDS';\n if(search)$('caption').textContent='全局搜索 / ARCHIVE INDEX';")
edit(h, "!settings&&!about&&!archives)printRows", "!settings&&!about&&!archives&&!search)printRows")

p = Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p, '                if(HOME.equals(url))return asset("index.html");', '''                if(HOME.equals(url))return asset("index.html");
                if(!r.isForMainFrame()&&"GET".equals(r.getMethod())&&url.equals(BASE+"global-project-index.json")){
                    try{return new WebResourceResponse("application/json","UTF-8",getAssets().open("global-project-index.json"));}
                    catch(java.io.IOException e){return block();}
                }''')
assets = Path('app/src/main/assets')
with (assets/'reading-rooms.js').open('a', encoding='utf-8') as f:
    f.write('\n'+(assets/'global-search.js').read_text(encoding='utf-8')+'\n')
