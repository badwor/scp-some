from pathlib import Path
import re

root=Path('app/src/main/java/cn/badwor/scip')
p=root/'OnlineSources.java'; s=p.read_text()
if 'static JSONObject article(String sourceUrl)' not in s:
    s=s.rstrip().removesuffix('}')+r'''
    static JSONObject article(String sourceUrl){
        URI source=URI.create(sourceUrl);
        try{
            URI target=source;
            org.jsoup.nodes.Document doc=null;
            for(int i=0;i<3;i++){
                if(!safe(target,Collections.singleton(WIKI)))throw new IOException("invalid host");
                HttpsURLConnection c=connect(target,"text/html");
                try{
                    int status=c.getResponseCode();
                    if(status>=300&&status<400){String next=c.getHeaderField("Location");if(next==null)break;target=target.resolve(next);continue;}
                    if(status!=200)throw new IOException("HTTP "+status);
                    doc=Jsoup.parse(new ByteArrayInputStream(read(c.getInputStream(),4*1024*1024)),null,target.toString());break;
                }finally{c.disconnect();}
            }
            if(doc==null)throw new IOException("missing document");
            Element title=doc.selectFirst("#page-title"),body=doc.selectFirst("#page-content");
            if(title==null||body==null)throw new IOException("missing content");
            body.select("script,style,iframe,object,embed,form,template,svg,.page-rate-widget-box").remove();
            for(Element a:body.select("a[href]")){
                String href=a.attr("href");
                if(href.startsWith("#"))continue;
                try{
                    URI next=target.resolve(href);
                    if("http".equals(next.getScheme())&&WIKI.equals(next.getHost()))next=URI.create("https:"+next.toString().substring(5));
                    if(safe(next,Collections.singleton(WIKI)))a.attr("href",next.toString());else a.removeAttr("href");
                }catch(IllegalArgumentException e){a.removeAttr("href");}
            }
            for(Element img:body.select("img")){
                String src=img.hasAttr("data-src")?img.absUrl("data-src"):img.absUrl("src");
                if(src.startsWith("http:"))src="https:"+src.substring(5);
                img.attr("src",src);
            }
            org.jsoup.safety.Safelist tags=new org.jsoup.safety.Safelist()
                .addTags("a","p","div","span","strong","em","b","i","u","s","del","ins","sup","sub","small","br","hr","h1","h2","h3","h4","h5","h6","ul","ol","li","dl","dt","dd","blockquote","pre","code","details","summary","figure","figcaption","table","caption","thead","tbody","tfoot","tr","th","td","img")
                .addAttributes(":all","id").addAttributes("a","href").addAttributes("img","src","alt")
                .addAttributes("td","colspan","rowspan").addAttributes("th","colspan","rowspan")
                .addProtocols("a","href","https","#").addProtocols("img","src","https").preserveRelativeLinks(true);
            String cleaned=Jsoup.clean(body.html(),target.toString(),tags);
            if(cleaned.trim().isEmpty())throw new IOException("empty article");
            String code=target.getPath().replaceFirst("^/","").toUpperCase(Locale.ROOT);
            return new JSONObject().put("title",title.text()).put("code",code).put("html",cleaned).put("source",sourceUrl).put("limited",true);
        }catch(java.net.SocketTimeoutException e){return articleError("请求超时，请重试。");}
        catch(Exception e){return articleError("无法读取档案正文，请稍后重试。");}
    }
    private static JSONObject articleError(String text){JSONObject o=new JSONObject();try{o.put("error",text);}catch(JSONException ignored){}return o;}
}
'''; p.write_text(s)

p=root/'MainActivity.java'; s=p.read_text()
if 'WebView terminal,reader,article,catalog;' in s:
    def cut(a,b,new=''):
        global s
        i=s.index(a); j=s.index(b,i+len(a)); s=s[:i]+new+s[j:]
    s=s.replace('WebView terminal,reader,article,catalog;', 'WebView terminal,article,catalog;')
    s=s.replace('lastUrl,extractor,template','lastUrl,template').replace('terminalMode,ready,failed,extracting,fromCatalog,resetHistory,','extracting,fromCatalog,')
    s=s.replace('terminal,reader,article,catalog','terminal,article,catalog')
    s=re.sub(r'^.*\bterminalMode=getPreferences.*\n|^.*\bterminalMode=true;getPreferences.*\n','',s,flags=re.M)
    s=s.replace('extractor=TerminalArticle.asset(this,"reader-mode.js");','').replace(';reader=make(true);',';')
    s=re.sub(r'^ *reader\.getSettings\(\).*\n','',s,flags=re.M)
    s=s.replace('setupCatalog();setupReader();setupArticle();','setupCatalog();setupArticle();')
    s=s.replace('if(w!=reader)bar.setVisibility(View.GONE);','bar.setVisibility(View.GONE);').replace('lock.loading(reader.getProgress());','lock.loading(0);')
    cut('    void browser(){','    WebView make(')
    cut('    void preference(','    void stopMotion(')
    cut('        if(reader.getVisibility()==View.VISIBLE){','\n    @Override public void onCreate', '    }\n')
    s=s.replace('for(WebView w:new WebView[]{reader,article})w.evaluateJavascript(js,null);','article.evaluateJavascript(js,null);')
    s=re.sub(r'\n\s*boolean styled=.*?\n\s*\}\);','',s,count=1,flags=re.S)
    s=re.sub(r'^.*this::browser\);\n','',s,flags=re.M)
    s=s.replace('if(lastUrl!=null)follow(lastUrl);','if(lastUrl!=null)openReader(lastUrl,fromCatalog);')
    cut('    void follow(','    void setupArticle(){')
    cut('            if(r.hasGesture()&&article.getVisibility()==View.VISIBLE){','            return true;', '''            if(r.hasGesture()&&article.getVisibility()==View.VISIBLE&&official(u))openReader(u.toString(),fromCatalog);
''')
    s=re.sub(r'            if\(extracting&&url\.equals\(articleUrl\).*?\n', '            if(extracting&&url.equals(articleUrl)){\n',s,count=1)
    s=s.replace('onPageCommitVisible(WebView w,String url)', 'onPageFinished(WebView w,String url)')
    s=s.replace('extracting=false;message("");show(article);curtain.setVisibility(View.GONE);','extracting=false;message("");show(article);syncTheme();applyReaderSettings();curtain.setVisibility(View.GONE);')
    s=s.replace('终端排版页加载失败，已保留原站。','终端排版页加载失败，请重试。')
    cut('    void extract(boolean user){','    void exportCard(){', '''    void openReader(String url,boolean catalogSource){
        if(url==null||!official(Uri.parse(url))||isDestroyed())return;
        cancelArticle();session++;lastUrl=url;fromCatalog=catalogSource;
        show(fromCatalog?catalog:terminal);startMotion(url);extracting=true;
        message("正在后台抓取并重排正文…");
        final int token=request;
        area.postDelayed(()->{if(token==request&&extracting)articleFailure("读取档案超时，请重试。");},20000);
        new Thread(()->{
            JSONObject data=OnlineSources.article(url);
            String html=TerminalArticle.render(template,data.toString(),url);
            runOnUiThread(()->{
                if(token!=request||isDestroyed())return;
                if(html==null){articleFailure(data.optString("error","无法整理档案正文，请重试。"));return;}
                articleUrl=TerminalArticle.LOCAL+token+".html";
                local=new ArticlePage(articleUrl,html.getBytes(StandardCharsets.UTF_8));
                lock.loading(95);article.loadUrl(articleUrl);
            });
        },"archive-fetch").start();
    }
    void cancelArticle(){request++;extracting=false;articleUrl=null;local=null;article.stopLoading();article.setVisibility(View.GONE);}
    void articleFailure(String text){readerBack();notice(text);}
    void closeReader(){
        session++;lastUrl=null;fromCatalog=false;cancelArticle();stopMotion();show(terminal);message("");terminal.requestFocus();
        terminal.evaluateJavascript("if(window.__homeCardReturn)window.__homeCardReturn()",null);
    }
    void readerBack(){
        if(fromCatalog&&(extracting||article.getVisibility()==View.VISIBLE)){
            session++;lastUrl=null;fromCatalog=false;cancelArticle();stopMotion();show(catalog);message("");return;
        }
        closeReader();
    }
    @Override public void onBackPressed(){
        if(currentMenu!=null){currentMenu.window.dismiss();return;}
        if(extracting||article.getVisibility()==View.VISIBLE||catalog.getVisibility()==View.VISIBLE){readerBack();return;}
        terminal.evaluateJavascript("(()=>{if(!$('boot').hidden){$('skip').click();return true}if($('drawer').open){$('close').click();return true}const b=document.querySelector('#desk:not([hidden]) > section:not([hidden]) .back');if(b){b.click();return true}return false})()",v->{if(!"true".equals(v))moveTaskToBack(true);});
    }
''')
    s=s.replace('if(url==null||!official(Uri.parse(url)))return;', 'if(url==null||!official(Uri.parse(url))||!("latest".equals(cardId)||"random".equals(cardId)))return;',1)
    assert not re.search(r'\breader\s*\.|show\(reader\)|setupReader\(|\.goBack\(',s)
    assert s.count('article.loadUrl(articleUrl)')==1
    p.write_text(s)

p=root/'OnlineActivity.java'; s=p.read_text()
if 'private TextView indexCover' in s:
    i=s.index('    @Override void setupCatalog'); j=s.index('    @Override void setupReader',i)
    catalog=s[i:j]
    client=s[s.index('    private static class Client'):]
    p.write_text('''package cn.badwor.scip;

import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.os.Bundle;
import android.view.View;
import android.webkit.*;

public final class OnlineActivity extends MainActivity {
    private static final String JOKES=BASE+"catalog-j.html", EXPLAINED=BASE+"catalog-ex.html";
    @Override public SharedPreferences getPreferences(int mode){return getSharedPreferences("MainActivity",mode);}
    @Override WebView make(boolean js){WebView w=super.make(js);w.setVerticalScrollBarEnabled(false);return w;}
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        String route=getIntent().getStringExtra("native_route"),target=getIntent().getStringExtra("native_url");
        if("online".equals(route)&&target!=null)openReader(target,false);
        else if("profile".equals(route)||"logs".equals(route)||"home".equals(route))finish();
    }
    @Override boolean isCatalog(String url){return super.isCatalog(url)||JOKES.equals(url)||EXPLAINED.equals(url);}
    @Override void openReader(String url,boolean catalogSource){
        String base="https://"+HOST+"/";String local=(base+"joke-scps").equals(url)?JOKES:(base+"scp-ex").equals(url)?EXPLAINED:null;
        if(!catalogSource&&local!=null&&terminal.getVisibility()==View.VISIBLE){message("");show(catalog);catalog.loadUrl(local);return;}
        super.openReader(url,catalogSource);
    }
'''+catalog+'''    @Override void setupArticle(){super.setupArticle();article.setWebViewClient(new Client(article.getWebViewClient()){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){WebResourceResponse x=super.shouldInterceptRequest(w,r);return x!=null?x:OnlineSources.image(r);}
    });}
'''+client)

p=root/'TerminalArticle.java'; s=p.read_text();p.write_text(s.replace('完整体验请切回原站模式。',''))
print('Reader source check: no source WebView, WebView history or raw article navigation')
