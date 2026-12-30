from pathlib import Path
import re

online=Path('app/src/main/java/cn/badwor/scip/OnlineSources.java')
s=online.read_text(encoding='utf-8')
if 'java.util.concurrent.ThreadLocalRandom' not in s:s=s.replace('import org.json.*;','import org.json.*;\nimport java.util.concurrent.ThreadLocalRandom;')
s=s.replace('}catch(Exception e){return out.put("online",false);}\n    }\n}', '}catch(Exception e){try{out.put("online",false);}catch(Exception ignored){}return out;}\n    }\n}')
online.write_text(s,encoding='utf-8')

main=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=main.read_text(encoding='utf-8')
# Remove any duplicate bridge block left by an interrupted/idempotent patch.
first=s.find('    final class HomeOnlineBridge {')
second=s.find('    /* bridge already patched */\n    final class HomeOnlineBridge {')
if first>=0 and second>first:
    end=second+len('    /* bridge already patched */\n')
    s=s[:first]+s[end:]
s=s.replace('OnlineSources.homeArticle("scp-173");','OnlineSources.homeArticle("scp-173",false);').replace('OnlineSources.homeArticle(random);','OnlineSources.homeArticle(random,true);')
if 'volatile JSONObject prefetchedFeatured' not in s:
    s=s.replace('ReaderLibrary library;','ReaderLibrary library;\n    volatile JSONObject prefetchedFeatured,prefetchedExcerpt;\n    volatile boolean homeFetchRunning,homePageReady;')
# Inject the startup prefetch bridge exactly once.
if 'void prefetchHomeOnline(){' not in s:
    marker='    void syncTheme(){'
    bridge='''    final class HomeOnlineBridge {
        @JavascriptInterface public void refresh(){prefetchHomeOnline();}
        @JavascriptInterface public void open(String url,String cardId){
            if(url==null||!official(Uri.parse(url)))return;
            runOnUiThread(()->{
                terminal.evaluateJavascript("window.__homeCardOpen('"+cardId.replace("'","")+"')",v->area.postDelayed(()->openReader(url,false),520));
            });
        }
    }
    void prefetchHomeOnline(){
        if(homeFetchRunning)return;
        homeFetchRunning=true;
        new Thread(()->{
            try{
                String[] pool={"scp-049","scp-173","scp-682","scp-3008","scp-cn-054"};
                String random=pool[ThreadLocalRandom.current().nextInt(pool.length)];
                prefetchedFeatured=OnlineSources.homeArticle("scp-173",false);
                prefetchedExcerpt=OnlineSources.homeArticle(random,true);
                runOnUiThread(this::applyPrefetchedHomeOnline);
            }finally{homeFetchRunning=false;}
        }).start();
    }
    void applyPrefetchedHomeOnline(){
        if(!homePageReady||terminal==null||prefetchedFeatured==null||prefetchedExcerpt==null)return;
        terminal.evaluateJavascript("window.__onlineHomeApply("+prefetchedFeatured.toString()+","+prefetchedExcerpt.toString()+")",null);
    }

'''
    s=s.replace(marker,bridge+marker,1)
# Existing bridge may lack open; add it to the first bridge if needed.
if '@JavascriptInterface public void open(String url,String cardId)' not in s:
    needle='''    final class HomeOnlineBridge {
        @JavascriptInterface public void refresh(){prefetchHomeOnline();}
    }'''
    repl='''    final class HomeOnlineBridge {
        @JavascriptInterface public void refresh(){prefetchHomeOnline();}
        @JavascriptInterface public void open(String url,String cardId){
            if(url==null||!official(Uri.parse(url)))return;
            runOnUiThread(()->terminal.evaluateJavascript("window.__homeCardOpen('"+cardId.replace("'","")+"')",v->area.postDelayed(()->openReader(url,false),520)));
        }
    }'''
    s=s.replace(needle,repl,1)
needle='terminal=make(true);terminal.addJavascriptInterface(new HomeOnlineBridge(),"ScipOnline");reader=make(true);'
if needle in s and 'prefetchHomeOnline();' not in s[s.index(needle):s.index(needle)+600]:s=s.replace(needle,needle+'\n        prefetchHomeOnline();',1)
old='''                if(!HOME.equals(url))return;
                terminal.evaluateJavascript("if(typeof window.__onlineHomeRefresh==='function')window.__onlineHomeRefresh()",null);'''
new='''                if(!HOME.equals(url))return;
                homePageReady=true;
                applyPrefetchedHomeOnline();
                if(prefetchedFeatured==null)prefetchHomeOnline();'''
s=s.replace(old,new,1)
# Return animation follows the same route back to the terminal homepage.
s=s.replace('''    void closeReader(){session++;ready=false;lastUrl=null;cancelArticle();stopMotion();show(terminal);reader.stopLoading();message("");terminal.requestFocus();}''','''    void closeReader(){session++;ready=false;lastUrl=null;cancelArticle();stopMotion();show(terminal);reader.stopLoading();message("");terminal.requestFocus();terminal.evaluateJavascript("if(window.__homeCardReturn)window.__homeCardReturn()",null);}''')
main.write_text(s,encoding='utf-8')

h=Path('index.html');s=h.read_text(encoding='utf-8')
# Make online cards use the native bridge instead of a plain URL jump.
s=s.replace('el.onclick=function(){location.assign(data.url)};', 'el.onclick=function(){if(window.ScipOnline&&window.ScipOnline.open)window.ScipOnline.open(data.url,id);else location.assign(data.url)};')
if 'window.__homeCardOpen' not in s:
    transition='''<script>
(function(){
  var curve='cubic-bezier(.16,.86,.24,1)';
  function card(id){var el=document.getElementById(id);return el?el.getBoundingClientRect():null}
  window.__homeCardOpen=function(id){
    var r=card(id);if(!r)return;
    window.__homeTransitionRect={left:r.left,top:r.top,width:r.width,height:r.height};
    var main=document.querySelector('main'),mask=document.createElement('div');mask.className='home-card-mask';mask.style.cssText='position:fixed;z-index:2147483646;pointer-events:none;background:var(--panel,#10231d);border:1px solid var(--edge,#34574a);border-radius:8px;left:'+r.left+'px;top:'+r.top+'px;width:'+r.width+'px;height:'+r.height+'px;box-shadow:0 12px 38px #0009;';document.body.append(mask);
    window.__homeTransitionMask=mask;
    mask.animate([{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:'8px'},{left:'0px',top:'0px',width:'100vw',height:'100vh',borderRadius:'0px'}],{duration:520,easing:curve,fill:'forwards'});
    if(main)main.animate([{transform:'scale(1)',filter:'brightness(1)',opacity:1},{transform:'scale(.94)',filter:'brightness(.22)',opacity:.35}],{duration:520,easing:curve,fill:'forwards'});
  };
  window.__homeCardReturn=function(){
    var r=window.__homeTransitionRect,old=window.__homeTransitionMask,main=document.querySelector('main');if(!r){if(old)old.remove();return;}
    var mask=old||document.createElement('div');if(!old){mask.className='home-card-mask';document.body.append(mask)}mask.style.cssText='position:fixed;z-index:2147483646;pointer-events:none;background:var(--panel,#10231d);border:1px solid var(--edge,#34574a);left:0;top:0;width:100vw;height:100vh;border-radius:0;box-shadow:0 12px 38px #0009;';
    mask.animate([{left:'0px',top:'0px',width:'100vw',height:'100vh',borderRadius:'0px'},{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:'8px'}],{duration:520,easing:curve,fill:'forwards'}).finished.then(function(){mask.remove();window.__homeTransitionMask=null});
    if(main)main.animate([{transform:'scale(.94)',filter:'brightness(.22)',opacity:.35},{transform:'scale(1)',filter:'brightness(1)',opacity:1}],{duration:520,easing:curve,fill:'forwards'});
  };
})();
</script>
'''
    if '</body>' in s:s=s.replace('</body>',transition+'</body>',1)
    h.write_text(s,encoding='utf-8')
