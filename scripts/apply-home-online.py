from pathlib import Path

online=Path('app/src/main/java/cn/badwor/scip/OnlineSources.java')
s=online.read_text(encoding='utf-8')
if 'static JSONObject homeArticle(' not in s:
    method='''    static JSONObject homeArticle(String slug){
        JSONObject out=new JSONObject();
        try{
            if(slug==null||!slug.matches("[a-z0-9][a-z0-9-]{0,90}"))throw new IOException("bad slug");
            URI source=URI.create("https://"+WIKI+"/"+slug);HttpsURLConnection c=connect(source,"text/html");byte[] html;
            try{if(c.getResponseCode()!=200)throw new IOException("HTTP "+c.getResponseCode());html=read(c.getInputStream(),2*1024*1024);}finally{c.disconnect();}
            org.jsoup.nodes.Document doc=Jsoup.parse(new String(html,StandardCharsets.UTF_8),source.toString());
            Element title=doc.selectFirst("#page-title");Element body=doc.selectFirst("#page-content");
            if(title==null||body==null)throw new IOException("missing article");
            String text=body.text().replaceAll("\\\\s+"," ").trim();if(text.length()>220)text=text.substring(0,220)+"…";
            out.put("title",title.text().trim()).put("excerpt",text).put("code",slug.toUpperCase(Locale.ROOT)).put("url",source.toString()).put("online",true);return out;
        }catch(Exception e){return out.put("online",false);}
    }
'''
    s=s.rsplit('\n}',1)[0]+'\n'+method+'}\n'
    online.write_text(s,encoding='utf-8')

main=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=main.read_text(encoding='utf-8')
if 'class HomeOnlineBridge' not in s:
    s=s.replace('import android.webkit.*;','import android.webkit.*;\nimport java.util.concurrent.ThreadLocalRandom;')
    s=s.replace('terminal=make(true);reader=', 'terminal=make(true);terminal.addJavascriptInterface(new HomeOnlineBridge(),"ScipOnline");reader=')
    marker='    void syncTheme(){'
    bridge='''    final class HomeOnlineBridge {
        @JavascriptInterface public void refresh(){
            new Thread(()->{
                String[] pool={"scp-049","scp-173","scp-682","scp-3008","scp-cn-054"};
                String random=pool[ThreadLocalRandom.current().nextInt(pool.length)];
                JSONObject featured=OnlineSources.homeArticle("scp-173");
                JSONObject excerpt=OnlineSources.homeArticle(random);
                runOnUiThread(()->{if(terminal==null)return;terminal.evaluateJavascript("window.__onlineHomeApply("+featured.toString()+","+excerpt.toString()+")",null);});
            }).start();
        }
    }

'''
    s=s.replace(marker,bridge+marker,1)
    old='''                if(!HOME.equals(url)||nativeLaunchApplied)return;nativeLaunchApplied=true;'''
    new='''                if(!HOME.equals(url))return;
                terminal.evaluateJavascript("if(typeof window.__onlineHomeRefresh==='function')window.__onlineHomeRefresh()",null);
                if(nativeLaunchApplied)return;nativeLaunchApplied=true;'''
    assert old in s;s=s.replace(old,new,1)
    main.write_text(s,encoding='utf-8')

# The home page keeps its local fallback, then lets the native bridge replace it with live data.
h=Path('index.html');s=h.read_text(encoding='utf-8')
if '__onlineHomeApply' not in s:
    needle='</body>'
    js='''<script>
window.__onlineHomeApply=function(featured,random){
  function put(id,data,label){
    var el=document.getElementById(id);if(!el||!data||data.online!==true)return;
    el.textContent='';var strong=document.createElement('strong'),small=document.createElement('small'),excerpt=document.createElement('span'),read=document.createElement('span');
    strong.textContent=data.title||'在线档案';small.textContent=(data.code||'ONLINE')+' · 官网在线';excerpt.className='excerpt';excerpt.textContent=data.excerpt||'正在读取在线档案摘要…';read.className='read';read.textContent='在线调阅 ↗';el.append(strong,small,excerpt,read);el.onclick=function(){location.assign(data.url)};el.setAttribute('aria-label',label+'：'+data.title);
  }
  put('latest',featured,'精选档案');put('random',random,'随机段落');
};
window.__onlineHomeRefresh=function(){if(window.ScipOnline&&document.getElementById('latest'))window.ScipOnline.refresh()};
</script>'''
    assert needle in s;s=s.replace(needle,js+needle,1);h.write_text(s,encoding='utf-8')
