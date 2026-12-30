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
            c=connect(source,"text/html");if(c.getResponseCode()!=200)throw new IOException("HTTP "+c.getResponseCode());
            org.jsoup.nodes.Document doc=Jsoup.parse(new String(read(c.getInputStream(),4*1024*1024),StandardCharsets.UTF_8),source.toString());
            Element title=doc.selectFirst("#page-title"),body=doc.selectFirst("#page-content");if(title==null||body==null)throw new IOException("missing content");
            body.select("script,style,link,iframe,object,embed,form,input,button,select,textarea,template,canvas,svg").remove();
            for(Element img:body.select("img")){String u=img.absUrl("src");if(!u.isEmpty())img.attr("src",u);img.removeAttr("srcset");img.removeAttr("onerror");}
            for(Element a:body.select("a[href]")){String u=a.absUrl("href");if(!u.isEmpty())a.attr("href",u);}
            String slug=source.getPath().replaceFirst("^/","");
            out.put("title",title.text().trim()).put("code",slug.toUpperCase(Locale.ROOT)).put("html",body.html()).put("source",source.toString()).put("limited",true);return out;
        }catch(Exception e){try{out.put("error",e.getMessage()==null?"fetch failed":e.getMessage());}catch(Exception ignored){}return out;}finally{if(c!=null)c.disconnect();}
    }
'''
    s=s.rsplit('\n}',1)[0]+'\n'+method+'}\n';online.write_text(s,encoding='utf-8')

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java');s=p.read_text(encoding='utf-8')
method='''    void nativeArticle(String url){
        final int token=++request;extracting=true;message("正在整理档案正文…");
        new Thread(()->{JSONObject data=OnlineSources.article(url);runOnUiThread(()->{
            if(token!=request||!url.equals(lastUrl))return;
            String html=TerminalArticle.render(template,data.toString(),url);
            if(html==null){articleFailure("在线档案整理失败，已返回终端。");return;}
            articleUrl=TerminalArticle.LOCAL+token+".html";local=new ArticlePage(articleUrl,html.getBytes(StandardCharsets.UTF_8));article.loadUrl(articleUrl);
        });}).start();
    }

'''
if 'void nativeArticle(String url)' not in s:s=s.replace('    void extract(boolean user){',method+'    void extract(boolean user){',1)
s=s.replace('''    void openReader(String url,boolean catalogSource){syncTheme();lastUrl=url;fromCatalog=catalogSource;resetHistory=true;ready=false;failed=false;session++;startMotion(url);cancelArticle();show(reader);message("");reader.loadUrl(url);}''','''    void openReader(String url,boolean catalogSource){syncTheme();lastUrl=url;fromCatalog=catalogSource;resetHistory=true;ready=false;failed=false;session++;startMotion(url);cancelArticle();show(terminal);reader.setVisibility(View.GONE);nativeArticle(url);}''')
s=s.replace('if(extracting&&url.equals(articleUrl)&&reader.getVisibility()==View.VISIBLE&&terminalMode)', 'if(extracting&&url.equals(articleUrl)&&terminalMode)')
p.write_text(s,encoding='utf-8')

online2=Path('app/src/main/java/cn/badwor/scip/OnlineActivity.java');o=online2.read_text(encoding='utf-8')
o=o.replace('if("online".equals(route)&&target!=null){lastUrl=target;fromCatalog=true;resetHistory=true;ready=false;failed=false;session++;startMotion(target);cancelArticle();show(reader);reader.loadUrl(target);}', 'if("online".equals(route)&&target!=null){lastUrl=target;fromCatalog=true;resetHistory=true;ready=false;failed=false;session++;startMotion(target);cancelArticle();show(terminal);reader.setVisibility(View.GONE);nativeArticle(target);}')
online2.write_text(o,encoding='utf-8')
