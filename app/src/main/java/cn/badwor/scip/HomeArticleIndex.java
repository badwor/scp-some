package cn.badwor.scip;

import android.content.Context;
import android.content.SharedPreferences;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;
import java.util.regex.Pattern;
import org.json.JSONObject;

final class HomeArticleIndex {
    private static final Pattern PATH=Pattern.compile("(?:[a-z0-9][a-z0-9_-]{0,31}:)?[a-z0-9][a-z0-9_-]{0,159}");
    private static final int HISTORY=20, ATTEMPTS=3;
    private static List<String> index;
    private HomeArticleIndex(){}
    static boolean valid(String path){return path!=null&&PATH.matcher(path).matches();}
    private static synchronized List<String> candidates(Context context){
        if(index!=null)return index;
        List<String> rows=new ArrayList<>();
        try(BufferedReader reader=new BufferedReader(new InputStreamReader(context.getAssets().open("home-article-index.txt"),StandardCharsets.UTF_8))){
            String path;
            while((path=reader.readLine())!=null)if(valid(path))rows.add(path);
            index=Collections.unmodifiableList(rows);
        }catch(IOException e){return Collections.emptyList();}
        return index;
    }
    static JSONObject[] draw(Context context,JSONObject oldFeatured,JSONObject oldExcerpt){
        List<String> all=candidates(context);
        SharedPreferences prefs=context.getSharedPreferences("home-article-index",Context.MODE_PRIVATE);
        LinkedHashSet<String> recent=new LinkedHashSet<>();
        for(String path:prefs.getString("recent","").split("\n"))if(valid(path))recent.add(path);
        Set<String> excluded=new HashSet<>(recent);
        for(JSONObject item:new JSONObject[]{oldFeatured,oldExcerpt})if(item!=null){
            String path=android.net.Uri.parse(item.optString("url")).getPath();
            if(path!=null&&path.length()>1)excluded.add(path.substring(1));
        }
        List<String> pool=new ArrayList<>();
        for(String path:all)if(!excluded.contains(path))pool.add(path);
        JSONObject[] pair=new JSONObject[]{new JSONObject(),new JSONObject()};
        long start=android.os.SystemClock.elapsedRealtime();
        ThreadLocalRandom rng=ThreadLocalRandom.current();
        int available=pool.size();
        for(int attempt=0;attempt<ATTEMPTS&&available>0;attempt++){
            for(int slot=0;slot<pair.length&&available>0;slot++){
                if(pair[slot].optBoolean("online"))continue;
                if(android.os.SystemClock.elapsedRealtime()-start>=14000)break;
                int i=rng.nextInt(available);String path=pool.get(i);
                pool.set(i,pool.get(--available));
                JSONObject item=OnlineSources.homeArticle(path,slot==1);
                if(item.optBoolean("online")){pair[slot]=item;recent.add(path);}
            }
        }
        while(recent.size()>HISTORY){Iterator<String> it=recent.iterator();it.next();it.remove();}
        prefs.edit().putString("recent",android.text.TextUtils.join("\n",recent)).apply();
        return pair;
    }
}
