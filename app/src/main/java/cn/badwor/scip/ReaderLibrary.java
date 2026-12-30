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
        return prefs.edit().putString(ITEMS,next.toString()).commit()&&!removed;
    }
    List<Entry> list(String kind){JSONArray a=entries();List<Entry> out=new ArrayList<>();for(int i=a.length()-1;i>=0;i--){JSONObject o=a.optJSONObject(i);if(o!=null&&(kind==null||kind.equals(o.optString("kind"))))out.add(new Entry(o.optString("url"),o.optString("title"),o.optString("kind"),o.optString("created")));}return out;}
    JSONObject settings(){try{return new JSONObject(prefs.getString(SETTINGS,"{}"));}catch(JSONException e){return new JSONObject();}}
    void setReading(int size,int width){JSONObject s=settings();try{s.put("fontSize",Math.max(14,Math.min(24,size)));s.put("lineWidth",Math.max(600,Math.min(900,width)));}catch(JSONException ignored){}prefs.edit().putString(SETTINGS,s.toString()).apply();}
    int fontSize(){return settings().optInt("fontSize",17);}
    int lineWidth(){return settings().optInt("lineWidth",720);}
    JSONObject exportData(){JSONObject root=new JSONObject();try{root.put("format","SCiP-Reader-Backup");root.put("version",1);root.put("items",entries());root.put("settings",settings());}catch(JSONException ignored){}return root;}
    boolean importData(JSONObject root){if(root==null||!"SCiP-Reader-Backup".equals(root.optString("format"))||root.optInt("version")!=1)return false;JSONArray a=root.optJSONArray("items");JSONObject st=root.optJSONObject("settings");if(a==null||a.length()>MAX_ITEMS)return false;JSONArray safe=new JSONArray();for(int i=0;i<a.length();i++){JSONObject o=a.optJSONObject(i);if(o==null)continue;String url=o.optString("url"),title=o.optString("title"),kind=o.optString("kind");if(!url.startsWith("https://")||title.length()>300||!("favorite".equals(kind)||"bookmark".equals(kind)))continue;try{safe.put(new Entry(url,title,kind,o.optString("created")).json());}catch(JSONException ignored){}}
        JSONObject safeSettings=st==null?new JSONObject():st;return prefs.edit().putString(ITEMS,safe.toString()).putString(SETTINGS,safeSettings.toString()).commit();}
}
