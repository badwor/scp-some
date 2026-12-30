from pathlib import Path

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
    s=s.rsplit('\n}',1)[0]+'\n'+method+'}\n';online.write_text(s,encoding='utf-8')

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
# Guard all optional reader references after the source WebView was removed.
s=s.replace('if(reader.getVisibility()==View.VISIBLE){', 'if(reader!=null&&reader.getVisibility()==View.VISIBLE){')
s=s.replace('lock.loading(reader.getProgress());', 'lock.loading(0);')
s=s.replace('if(reader.getVisibility()==View.VISIBLE){lock.loading(p);', 'if(reader!=null&&reader.getVisibility()==View.VISIBLE){lock.loading(p);')
# Keep native article flow intact if the patch is rerun.
if 'void nativeArticle(String url)' not in s:
    method='''    void nativeArticle(String url){
        final int token=++request;extracting=true;message("正在后台抓取并重排正文…");
        new Thread(()->{JSONObject data=OnlineSources.article(url);runOnUiThread(()->{
            if(token!=request||!url.equals(lastUrl))return;
            String html=TerminalArticle.render(template,data.toString(),url);
            if(html==null){articleFailure("后台抓取失败，已返回终端。");return;}
            articleUrl=TerminalArticle.LOCAL+token+".html";local=new ArticlePage(articleUrl,html.getBytes(StandardCharsets.UTF_8));extracting=false;show(article);article.loadUrl(articleUrl);
        });}).start();
    }
'''
    s=s.replace('    void extract(boolean user){',method+'    void extract(boolean user){',1)
p.write_text(s,encoding='utf-8')

# OnlineActivity is an old subclass and must not touch the removed reader instance.
p=Path('app/src/main/java/cn/badwor/scip/OnlineActivity.java')
s=p.read_text(encoding='utf-8')
s=s.replace('@Override void setupReader(){super.setupReader();addImages(reader);}', '@Override void setupReader(){super.setupReader();if(reader!=null)addImages(reader);}')
s=s.replace('private void addImages(WebView view){view.setWebViewClient', 'private void addImages(WebView view){if(view==null)return;view.setWebViewClient')
p.write_text(s,encoding='utf-8')
