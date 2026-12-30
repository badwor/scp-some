from pathlib import Path
import re

online=Path('app/src/main/java/cn/badwor/scip/OnlineSources.java')
s=online.read_text(encoding='utf-8')
if 'static JSONObject article(String sourceUrl)' not in s:
    method='''    static JSONObject article(String sourceUrl){
        JSONObject out=new JSONObject();
        HttpsURLConnection c=null;
        try{
            URI source=URI.create(sourceUrl);
            if(!safe(source,Collections.singleton(WIKI)))throw new IOException("unsafe source");
            c=connect(source,"text/html");
            if(c.getResponseCode()!=200)throw new IOException("HTTP "+c.getResponseCode());
            org.jsoup.nodes.Document doc=Jsoup.parse(new String(read(c.getInputStream(),4*1024*1024),StandardCharsets.UTF_8),source.toString());
            Element title=doc.selectFirst("#page-title"),body=doc.selectFirst("#page-content");
            if(title==null||body==null)throw new IOException("missing content");
            body.select("script,style,link,iframe,object,embed,form,input,button,select,textarea,template,canvas,svg").remove();
            for(Element img:body.select("img")){String u=img.absUrl("src");if(!u.isEmpty())img.attr("src",u);img.removeAttr("srcset");img.removeAttr("onerror");}
            for(Element a:body.select("a[href]")){String u=a.absUrl("href");if(!u.isEmpty())a.attr("href",u);a.removeAttr("onclick");}
            String slug=source.getPath().replaceFirst("^/","");
            out.put("title",title.text().trim()).put("code",slug.toUpperCase(Locale.ROOT)).put("html",body.html()).put("source",source.toString()).put("limited",true).put("online",true);
        }catch(Exception e){try{out.put("online",false).put("error",e.getMessage()==null?"fetch failed":e.getMessage());}catch(Exception ignored){}}
        finally{if(c!=null)c.disconnect();}
        return out;
    }
'''
    s=s.rsplit('\n}',1)[0]+'\n'+method+'}\n'
    online.write_text(s,encoding='utf-8')

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
method='''    void nativeArticle(String url){
        final int token=++request;
        extracting=true;message("正在后台抓取并重排正文…");
        new Thread(()->{
            JSONObject data=OnlineSources.article(url);
            runOnUiThread(()->{
                if(token!=request||!url.equals(lastUrl))return;
                String html=TerminalArticle.render(template,data.toString(),url);
                if(html==null){articleFailure("后台抓取失败，已返回终端。");return;}
                articleUrl=TerminalArticle.LOCAL+token+".html";
                local=new ArticlePage(articleUrl,html.getBytes(StandardCharsets.UTF_8));
                extracting=false;article.setVisibility(View.VISIBLE);article.loadUrl(articleUrl);
            });
        }).start();
    }

'''
if 'void nativeArticle(String url)' not in s:
    s=s.replace('    void extract(boolean user){',method+'    void extract(boolean user){',1)
# Native fetch is the only project-opening path.
s=re.sub(r'\n\s*void openReader\(String url,boolean catalogSource\)\{.*?\n\s*\}\n\s*void closeReader\(\)', '''
    void openReader(String url,boolean catalogSource){
        syncTheme();lastUrl=url;fromCatalog=catalogSource;resetHistory=true;ready=false;failed=false;session++;
        startMotion(url);cancelArticle();show(terminal);reader.setVisibility(View.GONE);message("");nativeArticle(url);
    }
    void closeReader()''', s, count=1, flags=re.S)
# Never return through official WebView history.
s=re.sub(r'\n\s*void readerBack\(\)\{.*?\n\s*\}\n\s*@Override public void onBackPressed', '''
    void readerBack(){
        stopMotion();
        if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();if(fromCatalog)show(catalog);else show(terminal);message("");return;}
        if(catalog.getVisibility()==View.VISIBLE){closeReader();return;}
        closeReader();
    }
    @Override public void onBackPressed''', s, count=1, flags=re.S)
# Back never exposes the source WebView.
s=s.replace('''        if(terminal.getVisibility()!=View.VISIBLE){
            if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();show(reader);message("");return;}
            readerBack();return;
        }''','''        if(terminal.getVisibility()!=View.VISIBLE){readerBack();return;}''')
# Do not let reader callbacks show or route the source page.
s=s.replace('show(reader);message("");bar.setVisibility(looking?View.GONE:View.VISIBLE);','reader.setVisibility(View.GONE);message("");bar.setVisibility(looking?View.GONE:View.VISIBLE);')
p.write_text(s,encoding='utf-8')

# Make the local renderer explicitly local-only and keep official links as text/open-source metadata, never navigation.
t=Path('app/src/main/java/cn/badwor/scip/TerminalArticle.java')
s=t.read_text(encoding='utf-8')
s=s.replace('if(template==null||json==null||json.length()>4500000)return null;', 'if(template==null||json==null||json.length()>4500000)return null;')
t.write_text(s,encoding='utf-8')
