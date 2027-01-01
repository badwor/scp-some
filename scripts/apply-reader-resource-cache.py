from pathlib import Path

root=Path('app/src/main/java/cn/badwor/scip')
def edit(p,a,b):
    s=p.read_text(encoding='utf-8');assert s.count(a)==1,(p,a,s.count(a));p.write_text(s.replace(a,b,1),encoding='utf-8')

p=root/'OnlineSources.java'
s=p.read_text(encoding='utf-8');a=s.index('    private static final Set<String> RASTER=');b=s.index('    private static boolean safe(',a)
s=s[:a]+'''    private static final Set<String> RASTER=new HashSet<>(Arrays.asList("image/png","image/jpeg","image/gif","image/webp","image/avif","image/bmp"));
    private static final java.util.concurrent.Semaphore IMAGE_SLOTS=new java.util.concurrent.Semaphore(4);
    private static final Object[] IMAGE_LOCKS=new Object[32];
    static{Arrays.setAll(IMAGE_LOCKS,i->new Object());}
'''+s[b:]
a=s.index('    static WebResourceResponse image(');b=s.index('    static WebResourceResponse catalog(',a)
s=s[:a]+'''    static WebResourceResponse image(WebResourceRequest r,ReaderResourceCache cache){
        if(r.isForMainFrame()||!"GET".equals(r.getMethod()))return null;
        ReaderResourceCache.Entry hit=picture(r.getUrl().toString(),cache);
        return hit==null?null:new WebResourceResponse(hit.mime,null,200,"OK",Map.of("Cache-Control","no-store","X-Content-Type-Options","nosniff"),new ByteArrayInputStream(hit.bytes));
    }
    static void prefetchReaderResources(String html,ReaderResourceCache cache){
        Element body=Jsoup.parseBodyFragment(html).body();
        Set<String> urls=new LinkedHashSet<>();
        for(Element img:body.select("img[src]"))urls.add(img.attr("src"));
        for(String url:urls){if(Thread.currentThread().isInterrupted())return;picture(url,cache);}
        urls.clear();
        for(Element frame:body.select("iframe[src]"))urls.add(frame.attr("src"));
        for(String url:urls){
            if(Thread.currentThread().isInterrupted())return;
            if(ReaderComponents.isAttachmentFrame(url))ReaderAttachment.load(url,cache);
        }
    }
    private static ReaderResourceCache.Entry picture(String raw,ReaderResourceCache cache){
        try{
            URI u=URI.create(raw.split("#",2)[0]);if(!imageUri(u))return null;
            String key=u.toString();
            synchronized(IMAGE_LOCKS[(key.hashCode()&0x7fffffff)%IMAGE_LOCKS.length]){
                ReaderResourceCache.Entry old=cache.read(key);
                if(old!=null&&old.fresh(System.currentTimeMillis()))return old;
                if(!IMAGE_SLOTS.tryAcquire(3,java.util.concurrent.TimeUnit.SECONDS))return old;
                try{
                    ReaderResourceCache.Entry fresh=download(u);
                    if(fresh!=null){cache.write(key,fresh.mime,fresh.bytes,fresh.time);return fresh;}
                    OperationLog.warn("reader.image_native_failed","target="+OperationLog.target(key)+" reason=unsupported_or_empty");
                }catch(IOException e){OperationLog.warn("reader.image_native_failed","target="+OperationLog.target(key)+" error="+OperationLog.failure(e));}
                finally{IMAGE_SLOTS.release();}
                return old;
            }
        }catch(InterruptedException e){Thread.currentThread().interrupt();return null;}
        catch(RuntimeException e){return null;}
    }
    private static boolean imageUri(URI u){
        String h=u.getHost(),path=u.getRawPath();
        return (safe(u,FILES)||("https".equals(u.getScheme())&&("scp-wiki.wikidot.com".equals(h)||WIKI.equals(h))&&u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)))
            &&path!=null&&path.startsWith("/local--files/")&&path.length()<=1200;
    }
    private static ReaderResourceCache.Entry download(URI u)throws IOException{
        long deadline=OperationLog.now()+12000;
        for(int i=0;i<3&&imageUri(u)&&OperationLog.now()<deadline;i++){
            HttpsURLConnection c=connect(u,"image/png,image/jpeg,image/webp,image/avif,image/gif,image/bmp");
            c.setRequestProperty("User-Agent","SCIP-NET Android Reader");c.setUseCaches(false);
            try{
                int status=c.getResponseCode();
                if(status==301||status==302||status==303||status==307||status==308){String dest=c.getHeaderField("Location");if(dest==null)return null;u=u.resolve(dest);continue;}
                if(status!=200)throw new IOException("HTTP "+status);
                String type=c.getContentType();if(type==null||c.getContentLengthLong()>8*1024*1024)return null;
                type=type.split(";",2)[0].trim().toLowerCase(Locale.ROOT);if(!RASTER.contains(type))return null;
                try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                    byte[] buffer=new byte[8192];int n;
                    while((n=in.read(buffer))!=-1){if(out.size()+n>8*1024*1024||OperationLog.now()>deadline||Thread.currentThread().isInterrupted())return null;out.write(buffer,0,n);}
                    return out.size()==0?null:new ReaderResourceCache.Entry(type,out.toByteArray(),System.currentTimeMillis());
                }
            }finally{c.disconnect();}
        }
        return null;
    }
'''+s[b:];p.write_text(s,encoding='utf-8')

p=root/'MainActivity.java'
edit(p,'    private ReaderPageCache pageCache;','''    private ReaderPageCache pageCache;
    ReaderResourceCache readerResources;
    private Thread readerPrefetch;
    private void prefetchReaderResources(String html){
        if(readerPrefetch!=null)readerPrefetch.interrupt();
        readerPrefetch=new Thread(()->OnlineSources.prefetchReaderResources(html,readerResources),"reader-resources");
        readerPrefetch.setPriority(Thread.MIN_PRIORITY);readerPrefetch.start();
    }''')
edit(p,'        pageCache=new ReaderPageCache(getCacheDir());','        pageCache=new ReaderPageCache(getCacheDir());\n        readerResources=new ReaderResourceCache(getCacheDir());')
edit(p,'ReaderAttachment.load(r.getUrl().toString())','ReaderAttachment.load(r.getUrl().toString(),readerResources)')
edit(p,'                article.loadUrl(articleUrl);','                article.loadUrl(articleUrl);\n                prefetchReaderResources(data.optString("html"));')
edit(p,'    @Override protected void onDestroy(){','    @Override protected void onDestroy(){if(readerPrefetch!=null)readerPrefetch.interrupt();')
edit(root/'OnlineActivity.java','OnlineSources.image(r)','OnlineSources.image(r,readerResources)')
