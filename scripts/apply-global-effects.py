from pathlib import Path

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')

def edit(old,new):
    global s
    assert s.count(old)==1,(old,s.count(old))
    s=s.replace(old,new,1)

edit('    void syncTheme(){', '''    private final android.os.Handler effectsHandler=new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable effectsTick=this::dispatchAnomaly;
    private String surfaceEffects;
    private boolean effectsForeground, effectsMotion=true;
    private long nextAnomaly;

    private void chooseAnomalyTime(){
        nextAnomaly=android.os.SystemClock.uptimeMillis()+java.util.concurrent.ThreadLocalRandom.current().nextLong(240000,360000);
    }
    private void queueAnomaly(long delay){
        effectsHandler.removeCallbacks(effectsTick);
        if(effectsForeground)effectsHandler.postDelayed(effectsTick,delay);
    }
    private WebView effectsSurface(){
        if(article!=null&&article.getVisibility()==View.VISIBLE)return article;
        if(catalog!=null&&catalog.getVisibility()==View.VISIBLE)return catalog;
        return terminal;
    }
    private boolean isLocalEffectsPage(WebView view){
        if(view==null||view.getUrl()==null)return false;
        String url=view.getUrl();
        return view==terminal?HOME.equals(url):view==catalog?isCatalog(url):view==article&&articleUrl!=null&&(url.equals(articleUrl)||url.startsWith(articleUrl+"#"));
    }
    private String effectsState(WebView view){
        final boolean visible=effectsForeground&&view==effectsSurface()&&view.getVisibility()==View.VISIBLE;
        String state="window.__scipAnomalyTest?.host("+visible+","+effectsMotion+","+(view!=terminal&&ThemeState.alert)+");";
        if(view!=terminal)state+="window.__scipLiveLights?.("+(visible&&ThemeState.alert)+");";
        return state;
    }
    private void syncEffectSurfaces(){
        for(WebView view:new WebView[]{terminal,catalog,article})if(isLocalEffectsPage(view))view.evaluateJavascript(effectsState(view),null);
    }
    private void installSurfaceEffects(WebView view){
        if(isLocalEffectsPage(view)&&surfaceEffects!=null)view.evaluateJavascript(surfaceEffects+effectsState(view),null);
    }
    private void dispatchAnomaly(){
        if(!effectsForeground||isDestroyed()||isFinishing())return;
        // Keep a single clock even while a load, transition or modal blocks the visible surface.
        queueAnomaly(5000);
        final WebView view=effectsSurface();
        if(ThemeState.alert||extracting||storyExiting||looking||currentMenu!=null||!isLocalEffectsPage(view))return;
        final long due=nextAnomaly;
        view.evaluateJavascript("window.__scipAnomalyTest?.playRandom()||''",value->{
            if(!effectsForeground||nextAnomaly!=due||isDestroyed()||value==null||value.length()<3||value.charAt(0)!=34||value.charAt(value.length()-1)!=34||!value.substring(1,value.length()-1).matches("[a-z]+"))return;
            String type=value.substring(1,value.length()-1);
            if(isLocalEffectsPage(terminal))terminal.evaluateJavascript("window.__scipIncident?.("+JSONObject.quote(type)+")",null);
            OperationLog.info("anomaly.effect","type="+value.substring(1,value.length()-1)+" surface="+(view==article?"article":view==catalog?"project_directory":"terminal"));
            chooseAnomalyTime();queueAnomaly(Math.max(0,nextAnomaly-android.os.SystemClock.uptimeMillis()));
        });
    }
    void syncTheme(){''')
edit("alert:document.body.classList.contains('alert')", "alert:document.body.classList.contains('alert'),motion:p.motion!==false")
edit('        if(terminal==null)return;\n        terminal.evaluateJavascript("(()=>{try{const p=', '        if(terminal==null||isDestroyed()||webViewUnavailable)return;\n        terminal.evaluateJavascript("(()=>{try{const p=')
edit('            try{Object raw=new JSONTokener(v).nextValue();JSONObject o=', '            if(isDestroyed()||webViewUnavailable)return;\n            try{Object raw=new JSONTokener(v).nextValue();JSONObject o=')
edit('applyTheme(o.optString("theme","green"),o.optBoolean("alert",false));', 'effectsMotion=o.optBoolean("motion",true);applyTheme(o.optString("theme","green"),o.optBoolean("alert",false));')
edit('        for(WebView w:new WebView[]{article,catalog})if(w.getVisibility()==View.VISIBLE)w.evaluateJavascript(js,null);', '        for(WebView w:new WebView[]{article,catalog})if(w.getVisibility()==View.VISIBLE)w.evaluateJavascript(js,null);\n        syncEffectSurfaces();')
i=s.index('        anomalyScript=TerminalArticle.asset(this,');j=s.index('\n',i)
edit(s[i:j],'''        surfaceEffects="window.__scipNativeEffects=true;\\n"+TerminalArticle.asset(this,"alarm-warning.js")+"\\n"+TerminalArticle.asset(this,"anomaly-events.js")+"\\n";
        template=TerminalArticle.asset(this,"reader-page.html");typing=TerminalArticle.asset(this,"article-motion.js");''')
edit('typing,articleUrl,anomalyScript,backupJson','typing,articleUrl,backupJson')
edit('    final class HomeOnlineBridge {','''    final class HomeOnlineBridge {
        @JavascriptInterface public void syncEffects(){runOnUiThread(()->{if(!isDestroyed()&&HOME.equals(terminal.getUrl()))syncTheme();});}''')
edit('                homePageReady=true;', '                homePageReady=true;\n                syncTheme();\n                syncEffectSurfaces();')
edit('if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();','if(isCatalog(url)&&w==catalog){installSurfaceEffects(w);if(catalog.getVisibility()==View.VISIBLE)syncTheme();}')
edit('            if(extracting&&url.equals(articleUrl)){\n                String imageHelp','            if(extracting&&url.equals(articleUrl)){\n                installSurfaceEffects(w);\n                String imageHelp')
edit('if(restoreCard)catalog.evaluateJavascript("window.__catalogCardReturn?.()",null);}', 'if(restoreCard)catalog.evaluateJavascript("window.__catalogCardReturn?.()",null);syncEffectSurfaces();}')
edit('OperationLog.info("app.pause", "");saveReading(false);', 'OperationLog.info("app.pause", "");effectsForeground=false;effectsHandler.removeCallbacks(effectsTick);if(!webViewUnavailable)syncEffectSurfaces();saveReading(false);')
edit('OperationLog.info("app.resume", "");if(!webViewUnavailable)syncTheme();', '''OperationLog.info("app.resume", "");if(!webViewUnavailable){effectsForeground=true;if(nextAnomaly==0)chooseAnomalyTime();queueAnomaly(Math.max(0,nextAnomaly-android.os.SystemClock.uptimeMillis()));syncTheme();}''')
edit('OperationLog.info("app.activity_destroyed","finishing="+isFinishing());', 'OperationLog.info("app.activity_destroyed","finishing="+isFinishing());effectsForeground=false;effectsHandler.removeCallbacks(effectsTick);')
p.write_text(s,encoding='utf-8')
