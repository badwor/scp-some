from pathlib import Path

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
def edit(old,new):
    global s
    assert s.count(old)==1,(old,s.count(old))
    s=s.replace(old,new,1)

edit('    void openReader(String url,boolean catalogSource){openReaderInternal', '    private ReaderPageCache pageCache;\n    void openReader(String url,boolean catalogSource){openReaderInternal')
edit('        super.onCreate(state);','        super.onCreate(state);\n        pageCache=new ReaderPageCache(getCacheDir());')
edit('menu.add("03  重新加载",lastUrl!=null,()->{if(lastUrl!=null)openReader(lastUrl,fromCatalog);});','menu.add("03  联网刷新",lastUrl!=null,()->{if(lastUrl!=null)openReaderInternal(lastUrl,fromCatalog,exitTitle,exitDesc,true);});')
edit('    private void openReaderInternal(String url,boolean catalogSource,String title,String desc){','''    private void openReaderInternal(String url,boolean catalogSource,String title,String desc){
        openReaderInternal(url,catalogSource,title,desc,false);
    }
    private static final class CachedArticle {
        final JSONObject data;
        final String html;
        CachedArticle(JSONObject data,String html){this.data=data;this.html=html;}
    }
    private CachedArticle renderCachedArticle(ReaderPageCache.Entry entry,String key,String url){
        if(entry==null)return null;
        try{
            JSONObject data=new JSONObject(entry.payload);
            if(!key.equals(ReaderLibrary.archiveKey(data.optString("source"))))return null;
            data.put("source",url);
            String html=TerminalArticle.render(template,data.toString(),url);
            return html==null?null:new CachedArticle(data,html);
        }catch(org.json.JSONException e){return null;}
    }
    private void openReaderInternal(String url,boolean catalogSource,String title,String desc,boolean forceRefresh){''')
edit('''            JSONObject data=OnlineSources.article(url);
            if(Thread.currentThread().isInterrupted())return;
            String html=TerminalArticle.render(template,data.toString(),url);
            runOnUiThread''','''            String key=ReaderLibrary.archiveKey(url);
            long now=System.currentTimeMillis();
            ReaderPageCache.Entry entry=key.isEmpty()?null:pageCache.read(key,now);
            CachedArticle cached=renderCachedArticle(entry,key,url);
            JSONObject data;
            String html, mode;
            if(!forceRefresh&&cached!=null&&entry.fresh(now)){
                data=cached.data;html=cached.html;mode="hit";
            }else{
                JSONObject fetched=OnlineSources.article(url);
                if(Thread.currentThread().isInterrupted())return;
                String rendered=TerminalArticle.render(template,fetched.toString(),url);
                if(rendered!=null){
                    data=fetched;html=rendered;mode="network";
                    if(!key.isEmpty()&&!pageCache.write(key,data.toString(),System.currentTimeMillis()))
                        OperationLog.warn("reader.cache_write_failed","target="+OperationLog.target(url));
                }else if(cached!=null){
                    data=cached.data;html=cached.html;mode="fallback";
                }else{
                    data=fetched;html=null;mode="unavailable";
                }
            }
            if(Thread.currentThread().isInterrupted())return;
            OperationLog.info("reader.cache","mode="+mode+" target="+OperationLog.target(url));
            runOnUiThread''')
edit('                readingTitle=data.optString("title",url);','''                if("fallback".equals(mode))notice("联网刷新失败，已打开上次缓存的正文");
                readingTitle=data.optString("title",url);''')
p.write_text(s,encoding='utf-8')
