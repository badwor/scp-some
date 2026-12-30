from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
# Replace the entire terminal setup method to keep its syntax and original file chooser behavior intact.
start=s.index('    void setupTerminal(){')
end=s.index('    void setupCatalog(){',start)
replacement='''    boolean terminalNavigation(WebView w,WebResourceRequest r){
        if(!r.isForMainFrame()||!HOME.equals(w.getUrl()))return true;
        Uri u=r.getUrl();String target=u.toString();
        if(official(u))openReader(target,false);
        else if("sciplocal://catalog/cn".equals(target)||"sciplocal://catalog/en".equals(target)){message("");show(catalog);catalog.loadUrl(target.endsWith("/cn")?CN:EN);}
        else if("sciplocal://export/card".equals(target)&&r.hasGesture())exportCard();return true;
    }
    void setupTerminal(){
        terminal.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){if(HOME.equals(r.getUrl().toString()))return asset("index.html");return r.isForMainFrame()?block():null;}
            @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return terminalNavigation(w,r);}
            @Override public void onPageFinished(WebView w,String url){
                if(!HOME.equals(url)||nativeLaunchApplied)return;nativeLaunchApplied=true;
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
'''
s=s[:start]+replacement+s[end:]
main.write_text(s)
