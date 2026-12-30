from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
# Ensure catalog theme is reapplied only after the separate catalog WebView has loaded.
old='''    void setupCatalog(){catalog.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&isCatalog(r.getUrl().toString())?asset("catalog.html"):block();}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!r.isForMainFrame())return true;if(isCatalog(r.getUrl().toString()))return false;if(isCatalog(w.getUrl())&&official(r.getUrl()))openReader(r.getUrl().toString(),true);return true;}
    });}'''
new='''    void setupCatalog(){catalog.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&isCatalog(r.getUrl().toString())?asset("catalog.html"):block();}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!r.isForMainFrame())return true;if(isCatalog(r.getUrl().toString()))return false;if(isCatalog(w.getUrl())&&official(r.getUrl()))openReader(r.getUrl().toString(),true);return true;}
        @Override public void onPageFinished(WebView w,String url){if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();}
    });}'''
if 'if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();' not in s:
    if old not in s: raise SystemExit('Could not find setupCatalog() anchor')
    s=s.replace(old,new)
# Native home is now launcher. Apply its saved theme/alarm and open requested section in the existing archive module.
if 'boolean nativeLaunchApplied' not in s:
    s=s.replace('boolean terminalMode,ready,failed,extracting,fromCatalog,resetHistory,motionAllowed,looking;', 'boolean terminalMode,ready,failed,extracting,fromCatalog,resetHistory,motionAllowed,looking,nativeLaunchApplied;')
needle='''        });
        terminal.setWebChromeClient(new WebChromeClient(){'''
bridge='''        });
        terminal.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){if(HOME.equals(r.getUrl().toString()))return asset("index.html");return r.isForMainFrame()?block():null;}
            @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return terminalNavigation(w,r);}
            @Override public void onPageFinished(WebView w,String url){
                if(!HOME.equals(url)||nativeLaunchApplied)return;nativeLaunchApplied=true;
                String nt=getIntent().getStringExtra("native_theme"),na=getIntent().getStringExtra("native_route");boolean alarm=getIntent().getBooleanExtra("native_alert",false);
                if(nt==null&&na==null)return;if(!"blue".equals(nt)&&!"gold".equals(nt)&&!"gray".equals(nt))nt="green";if(na==null)na="home";
                String js="(()=>{try{const p=JSON.parse(localStorage.getItem('cn07-settings')||'{}');p.theme='"+nt+"';localStorage.setItem('cn07-settings',JSON.stringify(p));document.body.dataset.theme=p.theme;if(typeof apply==='function')apply();if(!$('enter').hidden)$('enter').click();if("+alarm+"&&typeof alarm==='function')alarm(true);if('"+na+"'!=='home'&&typeof show==='function')show('"+na+"')}catch(e){}})()";
                w.evaluateJavascript(js,null);
            }
        });
        terminal.setWebChromeClient(new WebChromeClient(){'''
# The existing WebViewClient is replaced above by an equivalent client plus native handoff.
if 'nativeLaunchApplied=true' not in s:
    # Replace the full terminal client block using stable boundaries.
    start=s.index('        terminal.setWebViewClient(new WebViewClient(){',s.index('    void setupTerminal(){'))
    end=s.index('        terminal.setWebChromeClient(new WebChromeClient(){',start)
    s=s[:start]+bridge+s[end+len('        terminal.setWebChromeClient(new WebChromeClient(){'):]
    # Keep a dedicated navigation helper identical to the original interception behavior.
    helper='''    boolean terminalNavigation(WebView w,WebResourceRequest r){
        if(!r.isForMainFrame()||!HOME.equals(w.getUrl()))return true;
        Uri u=r.getUrl();String s=u.toString();
        if(official(u))openReader(s,false);
        else if("sciplocal://catalog/cn".equals(s)||"sciplocal://catalog/en".equals(s)){message("");show(catalog);catalog.loadUrl(s.endsWith("/cn")?CN:EN);}
        else if("sciplocal://export/card".equals(s)&&r.hasGesture())exportCard();return true;
    }

'''
    marker='    void setupTerminal(){'
    s=s.replace(marker,helper+marker,1)
main.write_text(s)
