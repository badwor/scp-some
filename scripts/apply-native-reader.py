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
# Remove the official source WebView instance from creation and hierarchy.
s=s.replace('terminal=make(true);terminal.addJavascriptInterface(new HomeOnlineBridge(),"ScipOnline");reader=make(true);', 'terminal=make(true);terminal.addJavascriptInterface(new HomeOnlineBridge(),"ScipOnline");reader=null;')
s=s.replace('for(WebView view:new WebView[]{terminal,reader,article,catalog})area.addView(view,new FrameLayout.LayoutParams(-1,-1));', 'for(WebView view:new WebView[]{terminal,article,catalog})area.addView(view,new FrameLayout.LayoutParams(-1,-1));')
# Guard all shared view/theme/destruction loops from the intentionally absent reader.
s=s.replace('for(WebView view:new WebView[]{terminal,reader,article,catalog})view.setVisibility(view==w?View.VISIBLE:View.GONE);', 'for(WebView view:new WebView[]{terminal,article,catalog})view.setVisibility(view==w?View.VISIBLE:View.GONE);')
s=s.replace('for(WebView w:new WebView[]{terminal,reader,article,catalog})w.setBackgroundColor(bg);', 'for(WebView w:new WebView[]{terminal,article,catalog})w.setBackgroundColor(bg);')
s=s.replace('terminalMode=getPreferences(MODE_PRIVATE).getBoolean("terminal_reader",false);', 'terminalMode=true;getPreferences(MODE_PRIVATE).edit().putBoolean("terminal_reader",true).apply();')
s=s.replace('lock.loading(reader.getProgress());','lock.loading(0);')
# Replace source-reader setup with a no-op. The homepage and local article renderer remain WebViews.
s=re.sub(r'    void setupReader\(\)\{.*?\n    \}\n    void setupArticle\(\)', '    void setupReader(){}\n    void setupArticle()', s, count=1, flags=re.S)
# The old extraction callback is no longer part of the flow.
s=re.sub(r'    void extract\(boolean user\)\{.*?\n    \}\n    void cancelArticle\(\)', '    void extract(boolean user){if(lastUrl!=null)nativeArticle(lastUrl);}\n    void cancelArticle()', s, count=1, flags=re.S)
# Native fetch is authoritative: it creates a local rendered route and never loads lastUrl into a WebView.
if 'void nativeArticle(String url)' not in s:
    native='''    void nativeArticle(String url){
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
                extracting=false;show(article);article.loadUrl(articleUrl);
            });
        }).start();
    }
'''
    s=s.replace('    void extract(boolean user){',native+'\n    void extract(boolean user){',1)
# Official links inside locally rendered articles are always parsed natively too.
old='''            if(r.hasGesture()&&article.getVisibility()==View.VISIBLE){
                if(official(u)){Uri current=Uri.parse(lastUrl);if(current.buildUpon().fragment(null).build().equals(u.buildUpon().fragment(null).build())&&u.getFragment()==null){preference(false);cancelArticle();message("");show(reader);}else follow(u.toString());}
                else external(u);
            }
            return true;'''
new='''            if(r.hasGesture()&&article.getVisibility()==View.VISIBLE){
                if(official(u)){openReader(u.toString(),fromCatalog);}
                else external(u);
            }
            return true;'''
s=s.replace(old,new,1)
# Single native entry point, no source WebView history to restore on return.
s=re.sub(r'    void openReader\(String url,boolean catalogSource\)\{.*?\n    \}\n    void closeReader\(\)', '''    void openReader(String url,boolean catalogSource){
        syncTheme();lastUrl=url;fromCatalog=catalogSource;ready=true;failed=false;resetHistory=true;session++;
        startMotion(url);cancelArticle();show(terminal);nativeArticle(url);
    }
    void closeReader()''', s, count=1, flags=re.S)
s=re.sub(r'    void readerBack\(\)\{.*?\n    \}\n    @Override public void onBackPressed', '''    void readerBack(){
        stopMotion();
        if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();if(fromCatalog)show(catalog);else closeReader();message("");return;}
        if(catalog.getVisibility()==View.VISIBLE){closeReader();return;}
        closeReader();
    }
    @Override public void onBackPressed''', s, count=1, flags=re.S)
s=s.replace('''        if(terminal.getVisibility()!=View.VISIBLE){
            if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();show(reader);message("");return;}
            readerBack();return;
        }''', '''        if(article.getVisibility()==View.VISIBLE||extracting){readerBack();return;}
        if(catalog.getVisibility()==View.VISIBLE){closeReader();return;}''')
# Ensure the completion callback never requires source-WebView visibility.
s=s.replace('if(extracting&&url.equals(articleUrl)&&reader.getVisibility()==View.VISIBLE&&terminalMode)', 'if(extracting&&url.equals(articleUrl)&&terminalMode)')
# Avoid source WebView from being destroyed or touched anywhere else.
s=s.replace('for(WebView w:new WebView[]{terminal,reader,article,catalog}){area.removeView(w);w.destroy();}', 'for(WebView w:new WebView[]{terminal,article,catalog}){area.removeView(w);w.destroy();}')
# Remove any remaining direct source-reader load/navigation statements.
s=s.replace('reader.loadUrl(url);','')
s=s.replace('reader.goBack();','closeReader();')
s=s.replace('reader.stopLoading();','')
p.write_text(s,encoding='utf-8')
