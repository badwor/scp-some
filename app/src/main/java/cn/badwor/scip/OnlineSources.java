package cn.badwor.scip;

import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Element;
import org.json.*;
import java.util.concurrent.ThreadLocalRandom;

final class OnlineSources {
    private static final String WIKI="scp-wiki-cn.wikidot.com";
    private static final Set<String> FILES=new HashSet<>(Arrays.asList("scp-wiki.wdfiles.com","scp-wiki-cn.wdfiles.com"));
    private static final Pattern SERIES=Pattern.compile("scp-series(-cn)?(?:-([2-9]|[1-9][0-9]))?");
    private static final Pattern SLUG=Pattern.compile("scp-(cn-)?([0-9]{1,5})(?:-(?:j|ex))?");
    private static final Pattern NUMBER=Pattern.compile("(?i)SCP-(?:CN-)?([0-9]{1,5})");
    private static final Set<String> RASTER=new HashSet<>(Arrays.asList("image/png","image/jpeg","image/gif","image/webp","image/avif","image/bmp"));
    private static final android.util.LruCache<String,Picture> CACHE=new android.util.LruCache<String,Picture>(12*1024*1024){@Override protected int sizeOf(String k,Picture p){return p.bytes.length;}};
    private static final java.util.concurrent.Semaphore IMAGE_SLOTS=new java.util.concurrent.Semaphore(3);
    private static class Picture { final String mime;final byte[] bytes;Picture(String m,byte[] b){mime=m;bytes=b;} }
    private static boolean safe(URI uri,Set<String> hosts){return "https".equals(uri.getScheme())&&hosts.contains(uri.getHost())&&uri.getRawUserInfo()==null&&(uri.getPort()==-1||uri.getPort()==443);}
    private static byte[] read(InputStream input,int limit)throws IOException{
        try(InputStream in=input;ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] buf=new byte[8192];int n;while((n=in.read(buf))!=-1){if(out.size()+n>limit)throw new IOException("limit");out.write(buf,0,n);}return out.toByteArray();
        }
    }
    private static HttpsURLConnection connect(URI u,String accept)throws IOException{
        HttpsURLConnection c=(HttpsURLConnection)u.toURL().openConnection();c.setInstanceFollowRedirects(false);c.setConnectTimeout(4500);c.setReadTimeout(5500);c.setRequestProperty("Accept",accept);return c;
    }
    static WebResourceResponse image(WebResourceRequest r){
        if(r.isForMainFrame()||!"GET".equals(r.getMethod()))return null;
        try{
            URI u=URI.create(r.getUrl().toString());if(!imageUri(u))return null;
            String key=u.toString();Picture hit=CACHE.get(key);
            if(hit==null){if(!IMAGE_SLOTS.tryAcquire())return null;try{hit=download(u);if(hit==null)return null;CACHE.put(key,hit);}finally{IMAGE_SLOTS.release();}}
            return new WebResourceResponse(hit.mime,null,200,"OK",Collections.singletonMap("X-Content-Type-Options","nosniff"),new ByteArrayInputStream(hit.bytes));
        }catch(Exception e){android.util.Log.d("SCiP-Reader","Image native load: "+e.getClass().getSimpleName());return null;}
    }
    private static boolean imageUri(URI u){return safe(u,FILES)&&u.getRawPath()!=null&&u.getRawPath().startsWith("/local--files/")&&u.getPath().matches("(?i).+\\.(png|jpe?g|gif|webp|avif|bmp)$");}
    private static Picture download(URI u)throws IOException{
        for(int i=0;i<3&&imageUri(u);i++){
            HttpsURLConnection c=connect(u,"image/png,image/jpeg,image/webp,image/avif,image/gif,image/bmp");
            try{
                int status=c.getResponseCode();
                if(status==301||status==302||status==303||status==307||status==308){String dest=c.getHeaderField("Location");if(dest==null)return null;u=u.resolve(dest);continue;}
                String type=c.getContentType();if(status!=200||type==null||c.getContentLengthLong()>8*1024*1024)return null;
                type=type.split(";",2)[0].trim().toLowerCase(Locale.ROOT);if(!RASTER.contains(type))return null;
                byte[] bytes=read(c.getInputStream(),8*1024*1024);if(bytes.length==0)return null;
                return new Picture(type,bytes);
            }finally{c.disconnect();}
        }
        return null;
    }
    static WebResourceResponse catalog(String series){
        Matcher kind=SERIES.matcher(series);
        if(!kind.matches())return json(400,"Bad Request","{}");
        boolean cn=kind.group(1)!=null;int volume=kind.group(2)==null?1:Integer.parseInt(kind.group(2));
        try{
            URI source=URI.create("https://"+WIKI+"/"+series);HttpsURLConnection c=connect(source,"text/html");byte[] html;
            try{if(c.getResponseCode()!=200)throw new IOException("catalog unavailable");html=read(c.getInputStream(),3*1024*1024);}finally{c.disconnect();}
            Element body=Jsoup.parse(new String(html,StandardCharsets.UTF_8),source.toString()).selectFirst("#page-content");
            if(body==null)throw new IOException("missing catalog");
            Set<String> volumes=new TreeSet<>();volumes.add(series);volumes.add(cn?"scp-series-cn":"scp-series");
            Map<String,JSONObject> entries=new LinkedHashMap<>();
            for(Element link:body.select("a[href]")){
                URI target;try{target=URI.create(link.absUrl("href"));}catch(IllegalArgumentException e){continue;}
                if(!("https".equals(target.getScheme())||"http".equals(target.getScheme()))||!WIKI.equals(target.getHost())||target.getRawUserInfo()!=null||target.getPort()!=-1)continue;
                String path=target.getPath();if(path==null||path.length()<2)continue;String slug=path.substring(1);
                Matcher s=SERIES.matcher(slug);if(s.matches()&&(s.group(1)!=null)==cn){volumes.add(slug);continue;}
                Element li=link.closest("li");if(li==null||!li.select("a[href]").first().equals(link)||slug.length()>100||!slug.matches("[a-z0-9][a-z0-9_-]*"))continue;
                String label=li.text();if(label.matches("(?is).*(?:\\[ACCESS DENIED\\]|\\[未翻译\\]|\\[未翻譯\\]|\\[文档编辑中\\]|\\[文檔編輯中\\]|\\[暂无条目\\]|\\[暫無條目\\]).*"))continue;
                Matcher id=SLUG.matcher(slug), visible=NUMBER.matcher(link.text());int n;
                if(id.matches()){if((id.group(1)!=null)!=cn)continue;n=Integer.parseInt(id.group(2));}
                else if(visible.find()&&link.text().toUpperCase(Locale.ROOT).startsWith(cn?"SCP-CN-":"SCP-")&& (link.text().toUpperCase(Locale.ROOT).startsWith("SCP-CN-")==cn)){n=Integer.parseInt(visible.group(1));}
                else continue;
                if(n<Math.max(1,(volume-1)*1000)||n>=volume*1000)continue;
                if(label.length()>240)label=label.substring(0,240);
                entries.putIfAbsent(slug,new JSONObject().put("slug",slug).put("n",n).put("title",label));
            }
            if(entries.isEmpty())throw new IOException("empty catalog");
            JSONArray rows=new JSONArray();for(JSONObject row:entries.values())rows.put(row);
            return json(200,"OK",new JSONObject().put("rows",rows).put("volumes",new JSONArray(volumes)).put("source",source.toString()).toString());
        }catch(Exception e){return json(502,"Bad Gateway","{}");}
    }
    private static WebResourceResponse json(int code,String reason,String body){return new WebResourceResponse("application/json","UTF-8",code,reason,Collections.singletonMap("Cache-Control","no-store"),new ByteArrayInputStream(body.getBytes(StandardCharsets.UTF_8)));}
    static JSONObject homeArticle(String slug,boolean randomParagraph){
        JSONObject out=new JSONObject();
        try{
            if(slug==null||!slug.matches("(?:[a-z0-9][a-z0-9_-]{0,31}:)?[a-z0-9][a-z0-9_-]{0,159}"))throw new IOException("bad slug");
            URI source=URI.create("https://"+WIKI+"/"+slug);HttpsURLConnection c=connect(source,"text/html");byte[] html;
            try{if(c.getResponseCode()!=200)throw new IOException("HTTP "+c.getResponseCode());html=read(c.getInputStream(),2*1024*1024);}finally{c.disconnect();}
            org.jsoup.nodes.Document doc=Jsoup.parse(new String(html,StandardCharsets.UTF_8),source.toString());
            Element title=doc.selectFirst("#page-title");Element body=doc.selectFirst("#page-content");
            if(title==null||body==null)throw new IOException("missing article");
            List<String> paragraphs=new ArrayList<>();
            for(Element p:body.select("p")){String text=p.text().replaceAll("\\s+"," ").trim();if(text.length()>=80)paragraphs.add(text);}
            String excerpt;
            if(paragraphs.isEmpty())excerpt=body.text().replaceAll("\\s+"," ").trim();
            else excerpt=paragraphs.get(randomParagraph?ThreadLocalRandom.current().nextInt(paragraphs.size()):0);
            if(excerpt.length()>240)excerpt=excerpt.substring(0,240)+"…";
            out.put("title",title.text().trim()).put("excerpt",excerpt).put("code",slug.toUpperCase(Locale.ROOT)).put("url",source.toString()).put("online",true);return out;
        }catch(Exception e){try{out.put("online",false);}catch(Exception ignored){}return out;}
    }
}
