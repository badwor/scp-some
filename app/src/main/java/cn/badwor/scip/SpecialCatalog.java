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

final class SpecialCatalog {
    static final String HOST="scp-wiki-cn.wikidot.com";
    static boolean accepts(String name){return name.matches("(?:joke-scps|scp-ex)(?:-cn)?");}
    static WebResourceResponse load(String name){
        HttpsURLConnection conn=null;
        try{
            URI source=URI.create("https://"+HOST+"/"+name);
            conn=(HttpsURLConnection)source.toURL().openConnection();
            conn.setInstanceFollowRedirects(false);conn.setConnectTimeout(5000);conn.setReadTimeout(6500);
            if(conn.getResponseCode()!=200)throw new IOException("Unavailable");
            Element root;
            try(InputStream in=conn.getInputStream();ByteArrayOutputStream data=new ByteArrayOutputStream()){
                byte[] buf=new byte[8192];int n;
                while((n=in.read(buf))!=-1){if(data.size()+n>2000000)throw new IOException("Too large");data.write(buf,0,n);}
                root=Jsoup.parse(new String(data.toByteArray(),StandardCharsets.UTF_8),source.toString()).selectFirst("#page-content");
            }
            if(root==null)throw new IOException("No catalog");
            // The official indexes use list items. Keep the original order and actual slugs.
            JSONArray rows=new JSONArray();Set<String> seen=new HashSet<>();
            for(Element li:root.select("li")){
                Element a=li.selectFirst("a[href]");if(a==null||a.closest("li")!=li||a.hasClass("newpage"))continue;
                URI u;try{u=URI.create(a.absUrl("href"));}catch(IllegalArgumentException e){continue;}
                if(!HOST.equalsIgnoreCase(u.getHost())||u.getRawUserInfo()!=null||u.getPort()!=-1||!("https".equals(u.getScheme())||"http".equals(u.getScheme())))continue;
                String path=u.getPath();if(path==null||!path.matches("/[a-z0-9][a-z0-9_-]{0,99}"))continue;
                String slug=path.substring(1), label=li.ownText().trim(), title=a.text().trim();
                String display=(title+" "+label).trim();
                if(display.isEmpty()||display.matches("(?is).*(?:\\[未翻[译譯]\\]|\\[禁止访问\\]|\\[ACCESS DENIED\\]).*")||accepts(slug))continue;
                boolean plainProject=slug.matches("scp-(?:cn-)?[0-9]{1,5}");
                if(plainProject||slug.startsWith("scp-series")||slug.endsWith("-tales-edition"))continue;
                boolean marker=slug.matches(".*-(?:j|ex)(?:-|$).*")||title.matches("(?i)^S[CP]{2}[- ].*");
                // Named proposals usually sit beside a dash-separated description.
                if(!marker&&!label.matches("^[\\s:：–—-]+.+"))continue;
                if(seen.add(slug))rows.put(new JSONObject().put("slug",slug).put("title",display.substring(0,Math.min(240,display.length()))));
            }
            if(rows.length()==0)throw new IOException("Empty index");
            return response(200,"OK",new JSONObject().put("rows",rows).put("source",source.toString()).toString());
        }catch(Exception e){return response(502,"Bad Gateway","{}");}finally{if(conn!=null)conn.disconnect();}
    }
    private static WebResourceResponse response(int code,String reason,String body){return new WebResourceResponse("application/json","UTF-8",code,reason,Collections.singletonMap("Cache-Control","no-store"),new ByteArrayInputStream(body.getBytes(StandardCharsets.UTF_8)));}
}
