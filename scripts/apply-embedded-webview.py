from pathlib import Path
import re

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
# Enforce an app-like embedded WebView: no zoom controls, no multi-window, no browser chrome.
needle='''        s.setJavaScriptCanOpenWindowsAutomatically(false);CookieManager.getInstance().setAcceptThirdPartyCookies(w,false);
        w.setBackgroundColor(0xff081310);return w;'''
replacement='''        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setSupportZoom(false);s.setBuiltInZoomControls(false);s.setDisplayZoomControls(false);s.setUseWideViewPort(false);s.setLoadWithOverviewMode(false);
        w.setHorizontalScrollBarEnabled(false);w.setVerticalScrollBarEnabled(false);w.setOverScrollMode(View.OVER_SCROLL_NEVER);
        w.setBackgroundColor(0xff081310);return w;'''
assert needle in s
s=s.replace(needle,replacement,1)
# Remove native reader menu item that offers an external browser.
s=re.sub(r'\n\s*menu\.add\("04  用浏览器打开 ↗",lastUrl!=null,this::browser\);','',s,count=1)
# Never expose the source WebView as a visible browser page. It remains an internal fetch surface.
s=s.replace('show(fromCatalog?catalog:terminal);startMotion(url);extracting=true;', 'show(fromCatalog?catalog:terminal);reader.setVisibility(View.GONE);startMotion(url);extracting=true;',1)
s=s.replace('void browser(){if(lastUrl!=null&&official(Uri.parse(lastUrl)))external(Uri.parse(lastUrl));}', 'void browser(){}',1)
# Block external navigation and window creation from all embedded pages.
s=s.replace('''        terminal.setWebViewClient(new WebViewClient(){''','''        terminal.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onCreateWindow(WebView v,boolean dialog,boolean userGesture,android.os.Message resultMsg){return false;}
        });
        terminal.setWebViewClient(new WebViewClient(){''',1)
# Add a common URL policy to article and catalog pages.
s=s.replace('''        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
            Uri u=r.getUrl();if(!r.isForMainFrame())return true;''','''        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
            Uri u=r.getUrl();if(!r.isForMainFrame())return true;''',1)
# Keep the existing internal article route; all non-official targets are already blocked/externalized.
p.write_text(s,encoding='utf-8')
