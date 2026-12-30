from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
# Keep one route helper; a prior patch inserted it twice.
block='''    boolean terminalNavigation(WebView w,WebResourceRequest r){
        if(!r.isForMainFrame()||!HOME.equals(w.getUrl()))return true;
        Uri u=r.getUrl();String s=u.toString();
        if(official(u))openReader(s,false);
        else if("sciplocal://catalog/cn".equals(s)||"sciplocal://catalog/en".equals(s)){message("");show(catalog);catalog.loadUrl(s.endsWith("/cn")?CN:EN);}
        else if("sciplocal://export/card".equals(s)&&r.hasGesture())exportCard();return true;
    }

'''
first=s.find(block)
if first>=0:
    pos=s.find(block,first+len(block))
    while pos>=0:
        s=s[:pos]+s[pos+len(block):]
        pos=s.find(block,first+len(block))
main.write_text(s)
