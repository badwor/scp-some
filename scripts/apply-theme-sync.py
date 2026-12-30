from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
# Re-apply theme after the catalog page has actually completed its initial navigation.
needle='''    void setupCatalog(){catalog.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&isCatalog(r.getUrl().toString())?asset("catalog.html"):block();}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!r.isForMainFrame())return true;if(isCatalog(r.getUrl().toString()))return false;if(isCatalog(w.getUrl())&&official(r.getUrl()))openReader(r.getUrl().toString(),true);return true;}
    });}'''
replacement='''    void setupCatalog(){catalog.setWebViewClient(new WebViewClient(){
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&isCatalog(r.getUrl().toString())?asset("catalog.html"):block();}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!r.isForMainFrame())return true;if(isCatalog(r.getUrl().toString()))return false;if(isCatalog(w.getUrl())&&official(r.getUrl()))openReader(r.getUrl().toString(),true);return true;}
        @Override public void onPageFinished(WebView w,String url){if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();}
    });}'''
if 'if(isCatalog(url)&&w==catalog&&catalog.getVisibility()==View.VISIBLE)syncTheme();' not in s and needle in s:s=s.replace(needle,replacement)
main.write_text(s)
