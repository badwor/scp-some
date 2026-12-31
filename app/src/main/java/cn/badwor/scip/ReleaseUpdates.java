package cn.badwor.scip;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONArray;
import org.json.JSONObject;

final class ReleaseUpdates {
    static final String PAGE="https://github.com/badwor/scp-some/releases";
    private static final String API="https://api.github.com/repos/badwor/scp-some/releases?per_page=30";
    private static final Pattern VERSION=Pattern.compile("(?i)^v?([0-9]{1,6})\\.([0-9]{1,6})\\.([0-9]{1,6})(?:-[0-9a-z][0-9a-z.-]{0,31})?$");
    private ReleaseUpdates(){}

    static int[] parts(String text){
        Matcher m=VERSION.matcher(text.trim());
        if(!m.matches())return null;
        return new int[]{Integer.parseInt(m.group(1)),Integer.parseInt(m.group(2)),Integer.parseInt(m.group(3))};
    }
    private static int compare(int[] a,int[] b){
        for(int i=0;i<3;i++){int c=Integer.compare(a[i],b[i]);if(c!=0)return c;}
        return 0;
    }
    static String result(JSONArray releases,String installed) throws Exception {
        int[] current=parts(installed);
        if(current==null)throw new IOException("unrecognized installed version");
        int[] best=null;boolean testing=false;
        for(int i=0;i<releases.length();i++){
            JSONObject r=releases.optJSONObject(i);
            if(r==null||r.optBoolean("draft"))continue;
            JSONArray assets=r.optJSONArray("assets");boolean apk=false;
            if(assets!=null)for(int j=0;j<assets.length();j++){
                JSONObject a=assets.optJSONObject(j);
                if(a!=null&&a.optString("name").toLowerCase(java.util.Locale.ROOT).endsWith(".apk")&&a.optLong("size")>0){apk=true;break;}
            }
            if(!apk)continue;
            int[] version=parts(r.optString("tag_name"));
            if(version==null)version=parts(r.optString("name"));
            if(version==null)continue;
            boolean pre=r.optBoolean("prerelease");
            if(best==null||compare(version,best)>0||(compare(version,best)==0&&testing&&!pre)){best=version;testing=pre;}
        }
        if(best==null)return "没有找到可识别版本的公开 APK。可打开 GitHub Release 查看。";
        if(compare(best,current)<=0)return "没有发现更新的公开版本。";
        return "发现新"+(testing?"测试版 ":"版本 ")+best[0]+"."+best[1]+"."+best[2]+"。请到 GitHub Release 查看。";
    }
    static String check(String installed) throws Exception {
        HttpsURLConnection c=(HttpsURLConnection)new URL(API).openConnection();
        try {
            c.setInstanceFollowRedirects(false);c.setConnectTimeout(4500);c.setReadTimeout(4500);
            c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("User-Agent","SCIP-NET");
            if(c.getResponseCode()!=200)throw new IOException("release request failed");
            long deadline=android.os.SystemClock.elapsedRealtime()+6000;
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] buf=new byte[8192];int n;
                while((n=in.read(buf))!=-1){
                    if(out.size()+n>2*1024*1024||android.os.SystemClock.elapsedRealtime()>deadline)throw new IOException("release response limit");
                    out.write(buf,0,n);
                }
                return result(new JSONArray(new String(out.toByteArray(),StandardCharsets.UTF_8)),installed);
            }
        }finally{c.disconnect();}
    }
}
