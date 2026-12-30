from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
# Catalog loads after the theme state was initially applied. Re-apply it on the
# actual catalog document after WebView finishes loading, not before navigation.
old='''    void setupCatalog(){catalog.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&isCatalog(r.getUrl().toString())?asset("catalog.html"):block();}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!r.isForMainFrame())return true;if(isCatalog(r.getUrl().toString()))return false;if(isCatalog(w.getUrl())&&official(r.getUrl()))openReader(r.getUrl().toString(),true);return true;}
    });}'''
new='''    void setupCatalog(){catalog.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&isCatalog(r.getUrl().toString())?asset("catalog.html"):block();}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!r.isForMainFrame())return true;if(isCatalog(r.getUrl().toString()))return false;if(isCatalog(w.getUrl())&&official(r.getUrl()))openReader(r.getUrl().toString(),true);return true;}
        @Override public void onPageFinished(WebView w,String url){if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();}
    });}'''
if old not in s: raise SystemExit('setupCatalog method anchor missing')
if 'if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();' not in s:s=s.replace(old,new)
main.write_text(s)
# Increment the fixed-signature app version for this actual fix.
g=root/'app/build.gradle'
t=g.read_text()
t=t.replace('versionCode 114','versionCode 115').replace("versionName '0.9.24'","versionName '0.9.25'")
g.write_text(t)
