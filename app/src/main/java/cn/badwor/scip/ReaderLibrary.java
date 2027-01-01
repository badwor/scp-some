package cn.badwor.scip;

import android.content.Context;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.List;

/** Small, versioned local reader library; all records remain on this device. */
final class ReaderLibrary {
    static final String PREFS="scip-reader-library-v1";
    static final String ITEMS="items";
    static final String SETTINGS="settings";
    static final int MAX_ITEMS=500;
    final SharedPreferences prefs;
    ReaderLibrary(Context c){prefs=c.getSharedPreferences(PREFS,Context.MODE_PRIVATE);}
    static final class Entry {
        final String url,title,kind,created;
        Entry(String u,String t,String k,String d){url=u;title=t;kind=k;created=d;}
        JSONObject json() throws JSONException {JSONObject o=new JSONObject();o.put("url",url);o.put("title",title);o.put("kind",kind);o.put("created",created);return o;}
    }
    JSONArray entries(){try{return new JSONArray(prefs.getString(ITEMS,"[]"));}catch(JSONException e){return new JSONArray();}}
    boolean contains(String url,String kind){JSONArray a=entries();for(int i=0;i<a.length();i++){JSONObject o=a.optJSONObject(i);if(o!=null&&url.equals(o.optString("url"))&&kind.equals(o.optString("kind")))return true;}return false;}
    boolean toggle(String url,String title,String kind,String created){
        JSONArray old=entries(),next=new JSONArray();boolean removed=false;
        for(int i=0;i<old.length();i++){JSONObject o=old.optJSONObject(i);if(o==null)continue;if(url.equals(o.optString("url"))&&kind.equals(o.optString("kind"))){removed=true;continue;}next.put(o);}
        if(!removed){if(next.length()>=MAX_ITEMS)throw new IllegalStateException("library full");try{next.put(new Entry(url,title,kind,created).json());}catch(JSONException e){return false;}}
        if(!prefs.edit().putString(ITEMS,next.toString()).commit())throw new IllegalStateException("library write failed");
        return !removed;
    }
    List<Entry> list(String kind){JSONArray a=entries();List<Entry> out=new ArrayList<>();for(int i=a.length()-1;i>=0;i--){JSONObject o=a.optJSONObject(i);if(o!=null&&(kind==null||kind.equals(o.optString("kind"))))out.add(new Entry(o.optString("url"),o.optString("title"),o.optString("kind"),o.optString("created")));}return out;}
    private JSONArray progressEntries(){
        try{return new JSONArray(prefs.getString("reading-progress","[]"));}catch(JSONException e){return new JSONArray();}
    }
    static String archiveKey(String url){
        if(url==null)return "";
        try{
            java.net.URI u=java.net.URI.create(url);
            String path=u.getRawPath();
            if(!"https".equals(u.getScheme())||!"scp-wiki-cn.wikidot.com".equalsIgnoreCase(u.getRawAuthority())||path==null||!path.matches("/[a-z0-9][a-z0-9_:-]{0,191}/?"))return "";
            if(path.endsWith("/"))path=path.substring(0,path.length()-1);
            return "https://scp-wiki-cn.wikidot.com"+path;
        }catch(IllegalArgumentException e){return "";}
    }
    String archiveTitle(String key){
        for(JSONArray rows:new JSONArray[]{progressEntries(),entries()}){
            for(int i=0;i<rows.length();i++){
                JSONObject row=rows.optJSONObject(i);
                if(row==null||!key.equals(archiveKey(row.optString("url"))))continue;
                String title=row.optString("title").trim();
                if(!title.isEmpty()&&!title.equals(key)&&!title.equals(row.optString("url")))return title;
            }
        }
        return key.substring(key.lastIndexOf('/')+1);
    }
    int progress(String url){
        String key=archiveKey(url);if(key.isEmpty())return 0;
        JSONArray rows=progressEntries();
        for(int i=0;i<rows.length();i++){JSONObject row=rows.optJSONObject(i);if(row!=null&&key.equals(row.optString("url")))return Math.max(0,Math.min(10000,row.optInt("progress")));}
        return 0;
    }
    void saveProgress(String url,String title,int progress){
        String key=archiveKey(url);if(key.isEmpty()||progress<0||progress>10000)return;
        JSONArray old=progressEntries(),next=new JSONArray();
        try{
            String label=title==null||title.trim().isEmpty()?key.substring(key.lastIndexOf('/')+1):title.trim();
            next.put(new JSONObject().put("url",key).put("title",label.substring(0,Math.min(240,label.length()))).put("progress",progress));
            for(int i=0;i<old.length()&&next.length()<100;i++){
                JSONObject row=old.optJSONObject(i);if(row!=null&&!key.equals(row.optString("url")))next.put(row);
            }
            prefs.edit().putString("reading-progress",next.toString()).apply();
        }catch(JSONException ignored){}
    }
    JSONObject shelf(){
        JSONObject result=new JSONObject();
        try{
            result.put("recent",progressEntries());
            for(String kind:new String[]{"favorite","bookmark"}){
                JSONArray rows=new JSONArray();
                for(Entry item:list(kind)){
                    String key=archiveKey(item.url);if(key.isEmpty())continue;
                    rows.put(item.json().put("url",key).put("progress",progress(key)));
                }
                result.put(kind,rows);
            }
        }catch(JSONException ignored){}
        return result;
    }
    JSONObject settings(){try{return new JSONObject(prefs.getString(SETTINGS,"{}"));}catch(JSONException e){return new JSONObject();}}
    void setReading(int size,int width){JSONObject s=settings();try{s.put("fontSize",Math.max(14,Math.min(24,size)));s.put("lineWidth",Math.max(600,Math.min(900,width)));}catch(JSONException ignored){}prefs.edit().putString(SETTINGS,s.toString()).apply();}
    int fontSize(){return settings().optInt("fontSize",17);}
    int lineWidth(){return settings().optInt("lineWidth",720);}
    JSONObject exportData(){JSONObject root=new JSONObject();try{root.put("format","SCiP-Reader-Backup");root.put("version",1);root.put("items",entries());root.put("settings",settings());}catch(JSONException ignored){}return root;}
    boolean importData(JSONObject root){if(root==null||!"SCiP-Reader-Backup".equals(root.optString("format"))||root.optInt("version")!=1)return false;JSONArray a=root.optJSONArray("items");JSONObject st=root.optJSONObject("settings");if(a==null||a.length()>MAX_ITEMS)return false;JSONArray safe=new JSONArray();for(int i=0;i<a.length();i++){JSONObject o=a.optJSONObject(i);if(o==null)continue;String url=o.optString("url"),title=o.optString("title"),kind=o.optString("kind");if(!url.startsWith("https://")||title.length()>300||!("favorite".equals(kind)||"bookmark".equals(kind)))continue;try{safe.put(new Entry(url,title,kind,o.optString("created")).json());}catch(JSONException ignored){}}
        JSONObject safeSettings=st==null?new JSONObject():st;return prefs.edit().putString(ITEMS,safe.toString()).putString(SETTINGS,safeSettings.toString()).commit();}
}
