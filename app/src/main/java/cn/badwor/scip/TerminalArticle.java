package cn.badwor.scip;

import android.content.Context;
import android.text.TextUtils;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;
import org.json.JSONTokener;

final class TerminalArticle {
    static final String LOCAL = "https://appassets.androidplatform.net/reading/";
    static String asset(Context context,String path){
        try(BufferedReader r=new BufferedReader(new InputStreamReader(context.getAssets().open(path),StandardCharsets.UTF_8))){
            StringBuilder b=new StringBuilder();String line;
            while((line=r.readLine())!=null)b.append(line).append('\n');
            return b.toString();
        }catch(IOException e){return null;}
    }
    static String render(String template,String json,String source){
        if(template==null||json==null||json.length()>4500000)return null;
        try{
            Object raw=new JSONTokener(json).nextValue();
            if(!(raw instanceof JSONObject))return null;
            JSONObject data=(JSONObject)raw;
            if(!source.equals(data.optString("source")))return null;
            String html=data.getString("html");if(html.isEmpty()||html.length()>750000)return null;
            return template.replace("{{CODE}}",TextUtils.htmlEncode(data.getString("code")))
                .replace("{{TITLE}}",TextUtils.htmlEncode(data.getString("title")))
                .replace("{{NOTICE}}",data.optBoolean("limited")?"<p class=\"notice\">此阅读副本可能省略动态组件、自定义效果或嵌入媒体。完整体验请切回原站模式。</p>":"")
                .replace("{{SOURCE}}",TextUtils.htmlEncode(source))
                .replace("{{BODY}}",html);
        }catch(Exception e){return null;}
    }
}
