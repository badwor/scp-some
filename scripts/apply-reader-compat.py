from pathlib import Path
import re
import subprocess

root=Path('app/src/main/java/cn/badwor/scip')
assets=Path('app/src/main/assets')
def edit(text, old, new):
    assert text.count(old)==1, old
    return text.replace(old,new,1)

p=root/'MainActivity.java';s=p.read_text(encoding='utf-8')
# Retain the local reader's CSP and both headers without Android 11 collection factories.
s=edit(s,'''java.util.Map.of("Cache-Control","no-store","Content-Security-Policy","default-src 'none'; img-src https:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'")''','articleHeaders()')
s=edit(s,'    void setupArticle(){','''    private static java.util.Map<String,String> articleHeaders(){
        java.util.Map<String,String> headers=new java.util.HashMap<>();
        headers.put("Cache-Control","no-store");
        headers.put("Content-Security-Policy","default-src 'none'; img-src https:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'");
        return headers;
    }
    private Thread articleFetch;
    private Runnable articleDeadline;
    private void clearArticleDeadline(){
        if(articleDeadline!=null){area.removeCallbacks(articleDeadline);articleDeadline=null;}
    }
    void setupArticle(){''')
s=edit(s,'            if(extracting&&url.equals(articleUrl)){','''            if(extracting&&url.equals(articleUrl)){
                String imageHelp=TerminalArticle.asset(MainActivity.this,"reader-image-status.js");
                if(imageHelp!=null)w.evaluateJavascript(imageHelp,null);''')
s=edit(s,'                extracting=false;message("");show(article);','                clearArticleDeadline();extracting=false;message("");show(article);')
s=edit(s,'storyFading=false;extracting=false;article.setAlpha(1f);show(article);','storyFading=false;clearArticleDeadline();extracting=false;article.setAlpha(1f);show(article);')
s=edit(s,'''        area.postDelayed(()->{if(token==request&&extracting)articleFailure("读取档案超时，请重试。");},20000);
        new Thread(()->{''','''        articleDeadline=()->{if(token==request&&extracting)articleFailure("读取档案超时，请重试。");};
        area.postDelayed(articleDeadline,20000);
        articleFetch=new Thread(()->{''')
s=edit(s,'            JSONObject data=OnlineSources.article(url);','''            JSONObject data=OnlineSources.article(url);
            if(Thread.currentThread().isInterrupted())return;''')
s=edit(s,'''                if(token!=request||isDestroyed())return;
                if(html==null)''','''                if(token!=request||isDestroyed())return;
                articleFetch=null;
                if(html==null)''')
s=edit(s,'        },"archive-fetch").start();','        },"archive-fetch");\n        articleFetch.start();')
s=edit(s,'        request++;clearStoryExit();','''        request++;clearArticleDeadline();
        if(articleFetch!=null){articleFetch.interrupt();articleFetch=null;}
        clearStoryExit();''')
# If a system WebView provider cannot initialize, fail cleanly instead of leaving a dead screen.
s=edit(s,'        terminal=make(true);','        try{\n        terminal=make(true);')
s,n=re.subn(r'(^\s*prefetchHomeOnline\(\);article=make\(true\);article\.getSettings\(\)\.setDomStorageEnabled\(false\);catalog=make\(true\);)',r'\1\n        }catch(RuntimeException | LinkageError e){\n            webViewUnavailable=true;notice("无法启动网页组件。请启用或更新 Android System WebView，再重开 SCIP-NET。");finish();return;\n        }',s,count=1,flags=re.M)
assert n==1
s=edit(s,'    private Thread articleFetch;','    boolean webViewUnavailable;\n    private Thread articleFetch;')
s=edit(s,'super.onResume();syncTheme();','super.onResume();if(!webViewUnavailable)syncTheme();')
s=edit(s,'protected void onDestroy(){','''protected void onDestroy(){if(webViewUnavailable){for(WebView w:new WebView[]{terminal,article,catalog})if(w!=null)w.destroy();super.onDestroy();return;}''')
p.write_text(s,encoding='utf-8')
p=root/'OnlineActivity.java';s=p.read_text(encoding='utf-8')
s=edit(s,'        super.onCreate(state);','        super.onCreate(state);\n        if(webViewUnavailable)return;')
p.write_text(s,encoding='utf-8')
p=root/'OnlineSources.java';s=p.read_text(encoding='utf-8')
s=edit(s,'int n;while((n=in.read(buf))!=-1){','int n;while(!Thread.currentThread().isInterrupted()&&(n=in.read(buf))!=-1){')
s=edit(s,'out.write(buf,0,n);}return out.toByteArray();','out.write(buf,0,n);}if(Thread.currentThread().isInterrupted())throw new InterruptedIOException();return out.toByteArray();')
s=edit(s,'            for(int i=0;i<3;i++){','            for(int i=0;i<3&&!Thread.currentThread().isInterrupted();i++){')
s=edit(s,'            if(doc==null)throw new IOException("missing document");','            if(Thread.currentThread().isInterrupted())throw new InterruptedIOException();\n            if(doc==null)throw new IOException("missing document");')
# Identify requests to the public wiki and negotiate Chinese responses consistently.
s=edit(s,'c.setRequestProperty("Accept",accept);return c;','c.setRequestProperty("Accept",accept);c.setRequestProperty("Accept-Language","zh-CN,zh;q=0.9,en;q=0.6");c.setRequestProperty("User-Agent","SCIP-NET Android Reader");return c;')
p.write_text(s,encoding='utf-8')
p=assets/'reader-page.html';s=p.read_text(encoding='utf-8')
s=edit(s,'</head>','<style>.reader-image-failure{display:inline-block;margin:.5em 0;padding:.35em .7em;border:1px solid var(--line);background:var(--paper);color:var(--soft);font-size:.85em}</style></head>')
p.write_text(s,encoding='utf-8')
assert not re.search(r'\b(?:Map|Set|List)\.of\s*\(', (root/'MainActivity.java').read_text())
subprocess.run(['node','--check',str(assets/'reader-image-status.js')],check=True)
subprocess.run(['node','scripts/check-reader-image-status.cjs'],check=True)
