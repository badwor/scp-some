package cn.badwor.scip;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import java.util.concurrent.ThreadLocalRandom;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.JSONTokener;
import org.json.JSONObject;

public class MainActivity extends Activity {
    static final String BASE="https://appassets.androidplatform.net/", HOME=BASE+"index.html", HOST="scp-wiki-cn.wikidot.com";
    static final String CN=BASE+"catalog-cn.html", EN=BASE+"catalog-en.html";
    static final int PICK=11,SAVE=12;
    WebView terminal,reader,article,catalog;
    FrameLayout area;
    ProgressBar bar;
    TextView status;
    Button controls;
    View curtain;
    ReaderMenu currentMenu;
    ArchiveMotion lock;
    String lastUrl,extractor,template,typing,articleUrl,anomalyScript,backupJson;
    ReaderLibrary library;
    volatile JSONObject prefetchedFeatured,prefetchedExcerpt;
    volatile boolean homeFetchRunning,homePageReady;
    volatile ArticlePage local;
    ValueCallback<Uri[]> pending;
    byte[] png;
    int request,session;
    boolean terminalMode,ready,failed,extracting,fromCatalog,resetHistory,motionAllowed,looking,nativeLaunchApplied;
    record ArticlePage(String url, byte[] body) {}

    int dp(int v){return Math.round(v*getResources().getDisplayMetrics().density);}
    boolean official(Uri u){return "https".equals(u.getScheme())&&HOST.equalsIgnoreCase(u.getEncodedAuthority());}
    boolean project(Uri u){return official(u)&&u.getPath()!=null&&u.getPath().matches("(?i)/scp-(cn-)?[0-9]{1,5}(-[a-z0-9]+)?/?");}
    boolean isCatalog(String s){return CN.equals(s)||EN.equals(s);}
    void notice(String s){Toast.makeText(this,s,Toast.LENGTH_SHORT).show();}
    void browser(){if(lastUrl!=null&&official(Uri.parse(lastUrl)))external(Uri.parse(lastUrl));}
    void external(Uri u){if(!"https".equals(u.getScheme())||u.getHost()==null||u.getUserInfo()!=null)return;
        try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(Exception e){notice("未找到可用浏览器");}}
    WebView make(boolean js){
        WebView w=new WebView(this);WebSettings s=w.getSettings();s.setJavaScriptEnabled(js);s.setDomStorageEnabled(js);
        s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setJavaScriptCanOpenWindowsAutomatically(false);CookieManager.getInstance().setAcceptThirdPartyCookies(w,false);
        w.setBackgroundColor(0xff081310);return w;
    }
    WebResourceResponse block(){return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",java.util.Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));}
    WebResourceResponse asset(String name){try{return new WebResourceResponse("text/html","UTF-8",getAssets().open(name));}catch(IOException e){return block();}}
    void show(WebView w){for(WebView view:new WebView[]{terminal,reader,article,catalog})view.setVisibility(view==w?View.VISIBLE:View.GONE);controls.setVisibility(w==terminal?View.GONE:View.VISIBLE);if(w!=reader)bar.setVisibility(View.GONE);}
    void message(String s){status.setText(s);status.setVisibility(s.isEmpty()?View.GONE:View.VISIBLE);}
    void preference(boolean enabled){terminalMode=enabled;getPreferences(MODE_PRIVATE).edit().putBoolean("terminal_reader",enabled).apply();}
    void stopMotion(){looking=false;lock.cancel();curtain.setVisibility(View.GONE);}
    void finishMotion(){looking=false;curtain.setVisibility(View.GONE);lock.finish();}
    void startMotion(String url){
        stopMotion();motionAllowed=false;if(!project(Uri.parse(url)))return;
        looking=true;final int visit=session;
        // Cover synchronously, before making the reader visible or starting a navigation.
        curtain.setVisibility(View.VISIBLE);
        area.postDelayed(()->{if(visit==session&&looking&&curtain.getVisibility()==View.VISIBLE)stopMotion();},1000);
        terminal.evaluateJavascript("(()=>{try{return document.body.classList.contains('motion')&&!matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){return false}})()",v->{
            if(visit!=session||!looking)return;
            motionAllowed="true".equals(v)&&android.animation.ValueAnimator.areAnimatorsEnabled();
            if(motionAllowed){lock.start();lock.loading(reader.getProgress());}
            curtain.setVisibility(View.GONE);
            if(!motionAllowed)looking=false;
            else area.postDelayed(()->{if(visit==session&&looking)stopMotion();},9000);
        });
    }

    final class HomeOnlineBridge {
        @JavascriptInterface public void refresh(){prefetchHomeOnline();}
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

    /* bridge already patched */
    final class HomeOnlineBridge {
        @JavascriptInterface public void refresh(){prefetchHomeOnline();}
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

    void syncTheme(){
        if(terminal==null)return;
        terminal.evaluateJavascript("(()=>{try{const p=JSON.parse(localStorage.getItem('cn07-settings')||'{}');return JSON.stringify({theme:p.theme||'green',alert:document.body.classList.contains('alert')})}catch(e){return '{}'}})()",v->{
            try{Object raw=new JSONTokener(v).nextValue();JSONObject o=new JSONObject(raw instanceof String?(String)raw:"{}");applyTheme(o.optString("theme","green"),o.optBoolean("alert",false));}catch(Exception ignored){}
        });
    }
    void applyTheme(String theme,boolean alert){
        ThemeState.set(theme,alert); int bg=ThemeState.background(),ink=ThemeState.ink(),edge=ThemeState.edge(),panel=ThemeState.panel();
        area.setBackgroundColor(bg); for(WebView w:new WebView[]{terminal,reader,article,catalog})w.setBackgroundColor(bg);
        if(lock!=null)lock.applyTheme(bg,ink,edge,alert); ReaderMenu.applyTheme(bg,ink,edge,panel,alert);
        String js="(()=>{const r=document.documentElement,b=document.body;if(!b)return;const a="+alert+",t='"+theme.replace("'","")+"';r.style.setProperty('--scip-bg',a?'#000':t==='blue'?'#09131f':t==='gold'?'#18140e':t==='gray'?'#101115':'#081310');r.style.setProperty('--scip-ink',a?'#ff998a':t==='blue'?'#96d5ff':t==='gold'?'#ffd28b':t==='gray'?'#e9e9ed':'#9ef2c6');r.style.setProperty('--scip-edge',a?'#66332f':t==='blue'?'#304f69':t==='gold'?'#655334':t==='gray'?'#474952':'#34574a');b.classList.add('scip-themed');b.classList.toggle('scip-alert',a)})()";
        for(WebView w:new WebView[]{article,catalog})if(w.getVisibility()==View.VISIBLE)w.evaluateJavascript(js,null);
        if(reader.getVisibility()==View.VISIBLE){
            String bgCss=alert?"#000":ThemeState.css(theme,"bg");
            String inkCss=alert?"#e1d7d5":ThemeState.css(theme,"ink");
            String shade=alert?"block":"none";
            String jsReader="(()=>{let s=document.getElementById('scip-theme');if(!s){s=document.createElement('style');s.id='scip-theme';document.head.appendChild(s)}s.textContent=`body{background:"+bgCss+" !important;color:"+inkCss+" !important}body:after{content:'';display:"+shade+";position:fixed;inset:0;pointer-events:none;z-index:2147483647;background:radial-gradient(ellipse at center,transparent 28%,#0005 100%)}`;})()";
            reader.evaluateJavascript(jsReader,null);
        }
    }

    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        library=new ReaderLibrary(this);
        terminalMode=getPreferences(MODE_PRIVATE).getBoolean("terminal_reader",false);
        extractor=TerminalArticle.asset(this,"reader-mode.js");anomalyScript=TerminalArticle.asset(this,"anomaly-events.js");template=TerminalArticle.asset(this,"reader-page.html").replace("default-src 'none'; img-src https:","default-src 'none'; script-src 'unsafe-inline'; img-src https:").replace("</body>","<script>"+anomalyScript+"</script></body>");typing=TerminalArticle.asset(this,"article-motion.js");
        FrameLayout root=new FrameLayout(this);root.setBackgroundColor(0xff081310);
        if(android.os.Build.VERSION.SDK_INT>=30){getWindow().setDecorFitsSystemWindows(false);root.setOnApplyWindowInsetsListener((v,in)->{
            android.graphics.Insets p=in.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());v.setPadding(p.left,p.top,p.right,p.bottom);return WindowInsets.CONSUMED;});}
        area=new FrameLayout(this);root.addView(area,new FrameLayout.LayoutParams(-1,-1));
        terminal=make(true);terminal.addJavascriptInterface(new HomeOnlineBridge(),"ScipOnline");reader=make(true);
        prefetchHomeOnline();article=make(true);article.getSettings().setDomStorageEnabled(false);catalog=make(true);
        reader.getSettings().setBuiltInZoomControls(true);reader.getSettings().setDisplayZoomControls(false);reader.getSettings().setUseWideViewPort(true);reader.getSettings().setLoadWithOverviewMode(true);
        for(WebView view:new WebView[]{terminal,reader,article,catalog})area.addView(view,new FrameLayout.LayoutParams(-1,-1));
        controls=new Button(this);controls.setText("≡");controls.setTypeface(Typeface.MONOSPACE);controls.setTextSize(25);controls.setTextColor(ReaderMenu.INK);controls.setPadding(0,0,0,0);controls.setContentDescription("阅读操作");
        controls.setBackground(new android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(0x329ef2c6),ReaderMenu.shape(ReaderMenu.BG,dp(5),dp(1)),null));controls.setElevation(dp(2));
        FrameLayout.LayoutParams floating=new FrameLayout.LayoutParams(dp(50),dp(50),Gravity.BOTTOM|Gravity.END);floating.setMargins(dp(16),0,dp(16),dp(16));root.addView(controls,floating);controls.setOnClickListener(v->menu());
        status=new TextView(this);status.setTextColor(0xffe3f1ea);status.setBackgroundColor(0xf0173127);status.setPadding(dp(12),dp(8),dp(12),dp(8));status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        FrameLayout.LayoutParams hint=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);hint.setMargins(dp(14),0,dp(14),dp(77));root.addView(status,hint);
        bar=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);root.addView(bar,new FrameLayout.LayoutParams(-1,dp(2),Gravity.BOTTOM));
        curtain=new View(this);curtain.setClickable(true);curtain.setBackgroundColor(0xff081310);curtain.setElevation(dp(7));curtain.setVisibility(View.GONE);root.addView(curtain,new FrameLayout.LayoutParams(-1,-1));
        lock=new ArchiveMotion(this);lock.setElevation(dp(8));lock.setOnClickListener(v->stopMotion());root.addView(lock,new FrameLayout.LayoutParams(-1,-1));
        setContentView(root);message("");show(terminal);setupTerminal();setupCatalog();setupReader();setupArticle();terminal.loadUrl(HOME);
    }
    String libraryUrl(){return lastUrl;}
    void toggleLibrary(String kind){
        if(libraryUrl()==null)return;
        try{boolean added=library.toggle(libraryUrl(),libraryUrl(),kind,String.valueOf(System.currentTimeMillis()));notice((added?"已加入":"已移除")+("favorite".equals(kind)?"收藏":"书签"));}
        catch(Exception e){notice("本地资料库已满");}
    }
    void readerSettings(){
        final String[] choices={"字体 17 / 标准宽度","字体 19 / 标准宽度","字体 21 / 标准宽度","字体 17 / 加宽阅读"};
        int checked=library.fontSize()==21?2:(library.fontSize()==19?1:(library.lineWidth()>760?3:0));
        new android.app.AlertDialog.Builder(this).setTitle("阅读设置 / LOCAL").setSingleChoiceItems(choices,checked,(d,which)->{
            library.setReading(which==1?19:which==2?21:17,which==3?820:720);applyReaderSettings();d.dismiss();
        }).setNegativeButton("取消",null).show();
    }
    void applyReaderSettings(){
        String js="(()=>{document.documentElement.style.setProperty('--scip-reader-size','"+library.fontSize()+"px');document.documentElement.style.setProperty('--scip-reader-width','"+library.lineWidth()+"px');document.querySelector('main')?.style.setProperty('max-width','var(--scip-reader-width)');document.body.style.fontSize='var(--scip-reader-size)'})()";
        for(WebView w:new WebView[]{reader,article})w.evaluateJavascript(js,null);
    }
    void backup(){
        backupJson=library.exportData().toString();
        try{startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/json").putExtra(Intent.EXTRA_TITLE,"SCiP-reader-backup.json"),13);}catch(Exception e){backupJson=null;notice("无法创建备份文件");}
    }
    void restore(){try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/json"),14);}catch(Exception e){notice("无法打开备份文件");}}

    void menu(){
        syncTheme();
        if(currentMenu!=null)currentMenu.window.dismiss();
        ReaderMenu menu=new ReaderMenu(this);currentMenu=menu;
        menu.window.setOnDismissListener(()->{if(currentMenu==menu)currentMenu=null;});
        menu.add("00  返回终端",true,this::closeReader);
        menu.add("05  收藏当前档案",lastUrl!=null,()->toggleLibrary("favorite"));
        menu.add("06  添加书签",lastUrl!=null,()->toggleLibrary("bookmark"));
        menu.add("07  阅读设置",true,this::readerSettings);
        menu.add("08  导出阅读器备份",true,this::backup);
        menu.add("09  导入阅读器备份",true,this::restore);
        if(catalog.getVisibility()!=View.VISIBLE){
            menu.add(fromCatalog?"01  上一页 / 项目目录":"01  上一页",true,this::readerBack);
            boolean styled=article.getVisibility()==View.VISIBLE||extracting;
            menu.add(styled?"02  切回原站模式":"02  切换到终端排版",ready&&!failed,()->{
                if(extracting||article.getVisibility()==View.VISIBLE){preference(false);cancelArticle();stopMotion();message("");show(reader);}else{preference(true);extract(true);}
            });
            menu.add("03  重新加载",lastUrl!=null,()->{if(lastUrl!=null)follow(lastUrl);});
            menu.add("04  用浏览器打开 ↗",lastUrl!=null,this::browser);
        }
        menu.show(controls);
    }
    boolean terminalNavigation(WebView w,WebResourceRequest r){
        if(!r.isForMainFrame()||!HOME.equals(w.getUrl()))return true;
        Uri u=r.getUrl();String s=u.toString();
        if(official(u))openReader(s,false);
        else if("sciplocal://catalog/cn".equals(s)||"sciplocal://catalog/en".equals(s)){message("");show(catalog);catalog.loadUrl(s.endsWith("/cn")?CN:EN);}
        else if("sciplocal://export/card".equals(s)&&r.hasGesture())exportCard();return true;
    }

void setupTerminal(){
        terminal.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){if(HOME.equals(r.getUrl().toString()))return asset("index.html");return r.isForMainFrame()?block():null;}
            @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return terminalNavigation(w,r);}
            @Override public void onPageFinished(WebView w,String url){
                if(!HOME.equals(url))return;
                homePageReady=true;
                applyPrefetchedHomeOnline();
                if(prefetchedFeatured==null)prefetchHomeOnline();
                if(nativeLaunchApplied)return;nativeLaunchApplied=true;
                String nt=getIntent().getStringExtra("native_theme"),route=getIntent().getStringExtra("native_route");boolean alarm=getIntent().getBooleanExtra("native_alert",false);
                if(nt==null&&route==null)return;if(!"blue".equals(nt)&&!"gold".equals(nt)&&!"gray".equals(nt))nt="green";if(route==null)route="home";
                String js="(()=>{try{const p=JSON.parse(localStorage.getItem('cn07-settings')||'{}');p.theme='"+nt+"';localStorage.setItem('cn07-settings',JSON.stringify(p));document.body.dataset.theme=p.theme;if(typeof apply==='function')apply();if(!$('enter').hidden)$('enter').click();if("+alarm+"&&typeof alarm==='function')alarm(true);if('"+route+"'!=='home'&&typeof show==='function')show('"+route+"')}catch(e){}})()";
                w.evaluateJavascript(js,null);
            }
        });
        terminal.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onShowFileChooser(WebView w,ValueCallback<Uri[]> cb,FileChooserParams p){
                if(pending!=null||!HOME.equals(w.getUrl()))return false;pending=cb;
                try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*").putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"image/jpeg","image/png","image/webp"}),PICK);}
                catch(Exception e){pending=null;cb.onReceiveValue(null);}return true;
            }
        });
    }
    void setupCatalog(){catalog.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&isCatalog(r.getUrl().toString())?asset("catalog.html"):block();}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!r.isForMainFrame())return true;if(isCatalog(r.getUrl().toString()))return false;if(isCatalog(w.getUrl())&&official(r.getUrl()))openReader(r.getUrl().toString(),true);return true;}
        @Override public void onPageFinished(WebView w,String url){if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();}
    });}
    void follow(String url){session++;startMotion(url);reader.loadUrl(url);}
    void injectAnomalies(WebView w){if(anomalyScript!=null)w.evaluateJavascript("if(!window.__scipAnomalyTest){"+anomalyScript+"}",null);}
    void setupReader(){
        reader.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){Uri u=r.getUrl();if(!r.isForMainFrame())return !"https".equals(u.getScheme());if(official(u)){if(r.hasGesture()&&u.getFragment()==null){session++;startMotion(u.toString());}return false;}if(r.hasGesture())external(u);return true;}
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&!official(r.getUrl())?block():null;}
            @Override public void onPageStarted(WebView w,String url,android.graphics.Bitmap f){
                if(!official(Uri.parse(url))||catalog.getVisibility()==View.VISIBLE||terminal.getVisibility()==View.VISIBLE)return;
                ready=false;failed=false;lastUrl=url;cancelArticle();show(reader);message("");bar.setVisibility(looking?View.GONE:View.VISIBLE);
            }
            @Override public void onPageFinished(WebView w,String url){
                if(official(Uri.parse(url)))injectAnomalies(w);
                if(!url.equals(lastUrl)||!url.equals(w.getUrl())||!official(Uri.parse(url))||reader.getVisibility()!=View.VISIBLE||failed)return;
                if(resetHistory){w.clearHistory();resetHistory=false;}
                ready=true;bar.setVisibility(View.GONE);syncTheme();if(terminalMode&&!extracting)extract(false);else if(!extracting)finishMotion();
            }
            @Override public void onReceivedError(WebView w,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()&&r.getUrl().toString().equals(lastUrl))fail(e.getDescription().toString());}
            @Override public void onReceivedHttpError(WebView w,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame()&&r.getUrl().toString().equals(lastUrl))fail("HTTP "+e.getStatusCode());}
        });
        reader.setWebChromeClient(new WebChromeClient(){@Override public void onProgressChanged(WebView w,int p){if(reader.getVisibility()==View.VISIBLE){lock.loading(p);bar.setProgress(p);bar.setVisibility(p==100||failed||looking?View.GONE:View.VISIBLE);}}});
    }
    void setupArticle(){article.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
            String url=r.getUrl().toString();ArticlePage p=local;
            if(r.isForMainFrame()){
                if(p==null||!p.url().equals(url))return block();
                return new WebResourceResponse("text/html","UTF-8",200,"OK",java.util.Map.of("Cache-Control","no-store","Content-Security-Policy","default-src 'none'; img-src https:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"),new ByteArrayInputStream(p.body()));
            }
            if(!"https".equals(r.getUrl().getScheme())||"appassets.androidplatform.net".equals(r.getUrl().getHost()))return block();return null;
        }
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
            Uri u=r.getUrl();if(!r.isForMainFrame())return true;
            if(articleUrl!=null&&u.toString().startsWith(articleUrl+"#"))return false;
            if(r.hasGesture()&&article.getVisibility()==View.VISIBLE){
                if(official(u)){Uri current=Uri.parse(lastUrl);if(current.buildUpon().fragment(null).build().equals(u.buildUpon().fragment(null).build())&&u.getFragment()==null){preference(false);cancelArticle();message("");show(reader);}else follow(u.toString());}
                else external(u);
            }
            return true;
        }
        @Override public void onPageCommitVisible(WebView w,String url){
            if(extracting&&url.equals(articleUrl)&&reader.getVisibility()==View.VISIBLE&&terminalMode){
                extracting=false;message("");show(article);curtain.setVisibility(View.GONE);
                final int token=request;final boolean play=motionAllowed;
                looking=false;
                lock.finish(()->{if(play&&request==token&&article.getVisibility()==View.VISIBLE&&typing!=null)article.evaluateJavascript(typing,null);});
            }
        }
        @Override public void onReceivedError(WebView w,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()&&r.getUrl().toString().equals(articleUrl))articleFailure("终端排版页加载失败，已保留原站。");}
        @Override public void onReceivedHttpError(WebView w,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame()&&r.getUrl().toString().equals(articleUrl))articleFailure("终端排版页加载失败，已保留原站。");}
    });}
    void extract(boolean user){
        if(!terminalMode||!ready||failed||reader.getVisibility()!=View.VISIBLE||extracting)return;
        final String url=reader.getUrl();
        if(url==null||!official(Uri.parse(url))||extractor==null||template==null){stopMotion();if(user)message("当前页面不能提取，仍显示原站。");return;}
        final int token=++request;extracting=true;lock.loading(100);message("正在整理档案正文…");
        area.postDelayed(()->{if(request==token&&extracting)articleFailure("终端排版超时，已保留原站。");},12000);
        reader.evaluateJavascript(extractor,result->{
            if(token!=request||!terminalMode||!url.equals(reader.getUrl())||reader.getVisibility()!=View.VISIBLE)return;
            String html=TerminalArticle.render(template,result,url);
            if(html==null){articleFailure("未找到可读正文，仍显示原站。");return;}
            articleUrl=TerminalArticle.LOCAL+token+".html";
            local=new ArticlePage(articleUrl,html.getBytes(StandardCharsets.UTF_8));
            article.setVisibility(View.VISIBLE);reader.bringToFront();article.loadUrl(articleUrl);
        });
    }
    void cancelArticle(){request++;extracting=false;articleUrl=null;local=null;article.stopLoading();article.setVisibility(View.GONE);}
    void articleFailure(String text){cancelArticle();stopMotion();show(reader);message(text);}
    void fail(String text){failed=true;ready=false;cancelArticle();stopMotion();bar.setVisibility(View.GONE);if(reader.getVisibility()==View.VISIBLE)message("中文分部加载失败："+text+"。可重试或打开浏览器。");}
    void openReader(String url,boolean catalogSource){syncTheme();lastUrl=url;fromCatalog=catalogSource;resetHistory=true;ready=false;failed=false;session++;startMotion(url);cancelArticle();show(reader);message("");reader.loadUrl(url);}
    void closeReader(){session++;ready=false;lastUrl=null;cancelArticle();stopMotion();show(terminal);reader.stopLoading();message("");terminal.requestFocus();}
    void readerBack(){stopMotion();if(catalog.getVisibility()==View.VISIBLE){closeReader();return;}if(!resetHistory&&reader.canGoBack()){session++;cancelArticle();show(reader);reader.goBack();}else if(fromCatalog){session++;ready=false;lastUrl=null;cancelArticle();show(catalog);reader.stopLoading();message("");}else closeReader();}
    @Override public void onBackPressed(){
        if(currentMenu!=null){currentMenu.window.dismiss();return;}
        if(lock.active()||curtain.getVisibility()==View.VISIBLE){stopMotion();return;}
        if(terminal.getVisibility()!=View.VISIBLE){readerBack();return;}
        terminal.evaluateJavascript("(()=>{if(!$('boot').hidden){$('skip').click();return true}if($('drawer').open){$('close').click();return true}const b=document.querySelector('#desk:not([hidden]) > section:not([hidden]) .back');if(b){b.click();return true}return false})()",v->{if(!"true".equals(v))moveTaskToBack(true);});
    }
    void exportCard(){
        if(png!=null)return;
        terminal.evaluateJavascript("document.getElementById('badge').toDataURL('image/png')",json->{
            try{String url=(String)new JSONTokener(json).nextValue();if(!url.startsWith("data:image/png;base64,"))throw new IOException();png=Base64.decode(url.substring(url.indexOf(',')+1),Base64.DEFAULT);startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/png").putExtra(Intent.EXTRA_TITLE,"SCiP-"+System.currentTimeMillis()+".png"),SAVE);}
            catch(Exception e){png=null;notice("导出失败");}
        });
    }
    @Override protected void onResume(){super.onResume();syncTheme();}

    @Override protected void onActivityResult(int code,int result,Intent data){
        super.onActivityResult(code,result,data);Uri u=result==RESULT_OK&&data!=null?data.getData():null;
        if(u!=null&&!"content".equals(u.getScheme()))u=null;
        if(code==PICK&&pending!=null){ValueCallback<Uri[]> cb=pending;pending=null;cb.onReceiveValue(u==null?null:new Uri[]{u});}
        if(code==SAVE){byte[] bytes=png;png=null;if(bytes==null||u==null)return;final Uri dest=u;
            new Thread(()->{try(OutputStream out=getContentResolver().openOutputStream(dest,"wt")){if(out==null)throw new IOException();out.write(bytes);}catch(Exception e){runOnUiThread(()->notice("保存失败"));return;}runOnUiThread(()->notice("工作证已保存"));}).start();}
        if(code==13&&backupJson!=null&&u!=null){String json=backupJson;backupJson=null;final Uri dest=u;
            new Thread(()->{try(OutputStream out=getContentResolver().openOutputStream(dest,"wt")){if(out==null)throw new IOException();out.write(json.getBytes(StandardCharsets.UTF_8));}catch(Exception e){runOnUiThread(()->notice("备份保存失败"));return;}runOnUiThread(()->notice("阅读器备份已导出"));}).start();}
        if(code==14&&u!=null){final Uri src=u;new Thread(()->{try(InputStream in=getContentResolver().openInputStream(src)){if(in==null)throw new IOException();StringBuilder b=new StringBuilder();byte[] buf=new byte[4096];for(int n;(n=in.read(buf))>0&&b.length()<2000000;)b.append(new String(buf,0,n,StandardCharsets.UTF_8));boolean ok=library.importData(new JSONObject(b.toString()));runOnUiThread(()->notice(ok?"阅读器备份已导入":"备份格式无效"));}catch(Exception e){runOnUiThread(()->notice("备份读取失败"));}}).start();}
    }
    @Override protected void onDestroy(){if(currentMenu!=null)currentMenu.window.dismiss();session++;cancelArticle();stopMotion();if(pending!=null)pending.onReceiveValue(null);for(WebView w:new WebView[]{terminal,reader,article,catalog}){area.removeView(w);w.destroy();}super.onDestroy();}
}
