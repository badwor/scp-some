package cn.badwor.scip;

import android.webkit.WebResourceResponse;
import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Element;

/** Fetch one allowlisted directory, never an article or a caller-supplied URL. */
final class RoomDirectory {
    private static final String HOST="scp-wiki-cn.wikidot.com", BASE="https://"+HOST+"/";
    private static String source(String key){
        switch(key){
            case "cn-original": return "scp-series-cn-1-tales-edition";
            case "translated": return "scp-series-1-tales-edition";
            case "featured": return "featured-tale-archive";
            case "top-all": return "top-rated-pages";
            case "top-scp": return rank("scp");
            case "top-tale": return rank("tale");
            case "top-goi": return rank("goiformat");
            case "top-month": return "top-rated-pages-this-month";
            default: return null;
        }
    }
    private static String rank(String k){return "top-rated-pages/page"+k+"_limit/1/all_range/-/"+k+"_range/others";}
    static WebResourceResponse load(String key){
        String path=source(key);
        if(path==null)return response(404,"Not Found","{}");
        HttpsURLConnection conn=null;
        try {
            String url=BASE+path;
            conn=(HttpsURLConnection)URI.create(url).toURL().openConnection();
            conn.setInstanceFollowRedirects(false);conn.setConnectTimeout(4500);conn.setReadTimeout(5000);
            if(conn.getResponseCode()!=200)throw new IOException("directory unavailable");
            long deadline=android.os.SystemClock.elapsedRealtime()+6500;
            Element body;
            try(InputStream in=conn.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] buf=new byte[8192];int n;
                while((n=in.read(buf))!=-1){
                    if(out.size()+n>8_000_000||android.os.SystemClock.elapsedRealtime()>deadline)throw new IOException("directory limit");
                    out.write(buf,0,n);
                }
                body=Jsoup.parse(new ByteArrayInputStream(out.toByteArray()),null,url).selectFirst("#page-content");
            }
            if(body==null)throw new IOException("missing directory");
            JSONArray rows=parse(body,key);
            if(rows.length()<8)throw new IOException("incomplete directory");
            return response(200,"OK",new JSONObject().put("rows",rows).toString());
        }catch(Exception e){return response(502,"Bad Gateway","{}");}
        finally{if(conn!=null)conn.disconnect();}
    }
    static JSONArray parse(Element root,String key) throws JSONException {
        root.select("#toc,.pager,.page-tags,.footnotes-footer,script,style").remove();
        Map<String,JSONArray> rows=new LinkedHashMap<>();
        boolean rank=key.startsWith("top-"),featured="featured".equals(key);
        if(rank){
            for(Element tr:root.select("tr")){
                List<Element> cols=new ArrayList<>();
                for(Element col:tr.children())if(col.tagName().equals("td"))cols.add(col);
                if(cols.size()<3)continue;
                try{add(rows,cols.get(0).selectFirst("a[href]"),Integer.parseInt(cols.get(1).text().replaceAll("[\\s,]+","")),key);}
                catch(NumberFormatException ignored){}
            }
        }else if(featured){
            for(Element a:root.select("a[href]"))add(rows,a,null,key);
        }else{
            for(Element li:root.select("li li")){
                Element a=li.selectFirst("a[href]");
                if(a==null||a.closest("li")!=li)continue;
                String foreign="translated".equals(key)?"CN":"EN|JP|RU|KO|FR|PL|ES|DE";
                if(li.text().matches("(?is).*\\b(?:"+foreign+")\\b.*"))continue;
                add(rows,a,null,key);
            }
        }
        List<JSONArray> ordered=new ArrayList<>(rows.values());
        if(rank)ordered.sort((a,b)->Integer.compare(b.optInt(2),a.optInt(2)));
        JSONArray result=new JSONArray();for(JSONArray row:ordered)result.put(row);
        return result;
    }
    private static void add(Map<String,JSONArray> rows,Element a,Integer score,String key){
        if(a==null||a.hasClass("newpage")||a.attr("href").startsWith("#")||rows.size()>=4000)return;
        URI u;try{u=URI.create(a.absUrl("href"));}catch(IllegalArgumentException e){return;}
        if(!HOST.equals(u.getRawAuthority())||!("http".equals(u.getScheme())||"https".equals(u.getScheme())))return;
        String path=u.getRawPath(),title=a.text().trim();
        if(path==null||!path.matches("/[a-z0-9][a-z0-9-]{0,99}/?")||title.isEmpty())return;
        String slug=path.substring(1).replace("/","");
        if(slug.matches("main|foundation-tales(?:-cn)?|featured-tale-archive|tales-by-(?:genre|page-name)")||slug.endsWith("-tales-edition"))return;
        if(score==null&&!"featured".equals(key)&&slug.matches("(?:scp|spc)-(?:cn-)?[0-9]{1,5}(?:-[a-z0-9]+)?"))return;
        JSONArray row=new JSONArray().put(slug).put(title.substring(0,Math.min(240,title.length()))).put(score==null?JSONObject.NULL:score);
        if("featured".equals(key)){
            Element parent=a.closest("p,li"), notes=null;
            if(parent!=null&&parent.selectFirst("a[href]")==a){
                if(parent.tagName().equals("p"))notes=parent.nextElementSibling();
                else for(Element child:parent.children())if(child.tagName().matches("ul|ol")){notes=child;break;}
            }
            Element note=notes!=null&&notes.tagName().matches("ul|ol")?notes.selectFirst("li"):null;
            if(note!=null){String desc=note.text().split("(?<=[。！？])",2)[0];
                if(desc.length()>=8&&!desc.matches("(?is)^(?:作者|译者|譯者|翻译|by[ :]).*"))row.put(desc.substring(0,Math.min(200,desc.length())));}
        }
        rows.putIfAbsent(slug,row);
    }
    private static WebResourceResponse response(int status,String reason,String json){
        return new WebResourceResponse("application/json","UTF-8",status,reason,Collections.singletonMap("Cache-Control","no-store"),new ByteArrayInputStream(json.getBytes(StandardCharsets.UTF_8)));
    }
}
