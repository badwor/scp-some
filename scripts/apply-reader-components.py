from pathlib import Path
import subprocess

root=Path('app/src/main/java/cn/badwor/scip')
assets=Path('app/src/main/assets')
def edit(p,old,new):
    s=p.read_text(encoding='utf-8');assert s.count(old)==1,(p,old)
    p.write_text(s.replace(old,new,1),encoding='utf-8')

p=root/'OnlineSources.java'
edit(p,'            body.select("script,style,iframe,object,embed,form,template,svg,.page-rate-widget-box").remove();','''            body.select("script,style,template,svg,.page-rate-widget-box").remove();
            ReaderComponents.convert(body);''')
edit(p,'"details","summary","figure"','"details","summary","ruby","rt","rp","audio","video","iframe","figure"')
edit(p,'.addAttributes(":all","id").addAttributes("a","href")','.addAttributes(":all","id").addAttributes("div","class").addAttributes("span","class").addAttributes("ul","class").addAttributes("li","class").addAttributes("details","open").addAttributes("audio","src","controls","preload","aria-label","class").addAttributes("video","src","controls","preload","aria-label","playsinline","class").addAttributes("iframe","src","sandbox","referrerpolicy","title","loading").addAttributes("a","href")')
edit(p,'.addProtocols("a","href","https","#").addProtocols("img","src","https")','.addProtocols("a","href","https","#").addProtocols("img","src","https").addProtocols("audio","src","https").addProtocols("video","src","https").addProtocols("iframe","src","https")')
edit(root/'MainActivity.java','                if(imageHelp!=null)w.evaluateJavascript(imageHelp,null);','''                if(imageHelp!=null)w.evaluateJavascript(imageHelp,null);
                String components=TerminalArticle.asset(MainActivity.this,"reader-components.js");
                if(components!=null)w.evaluateJavascript(components,null);''')
# Both policies apply. Grant only the official anonymous HTML endpoints and media hosts.
old_policy="img-src https:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
frame="frame-src https://scp-wiki-cn.wdfiles.com/local--html/; "
media="media-src https://scp-wiki-cn.wikidot.com https://scp-wiki-cn.wdfiles.com https://scp-wiki.wdfiles.com; "
new_policy=old_policy.replace("img-src https:; ","img-src https:; "+frame+media,1)
edit(root/'MainActivity.java',old_policy,new_policy)
edit(assets/'reader-page.html',old_policy,new_policy)
# Do not grant normal WebView navigation to anonymous frames or touch the terminal bridge.
edit(root/'MainActivity.java','    void setupArticle(){article.setWebViewClient(new WebViewClient(){\n        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){','    void setupArticle(){article.setWebViewClient(new WebViewClient(){\n        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){\n            if(!r.isForMainFrame()&&ReaderComponents.isAttachmentFrame(r.getUrl().toString())&&!"GET".equals(r.getMethod()))return block();')
edit(root/'MainActivity.java', '            Uri u=r.getUrl();if(!r.isForMainFrame())return true;\n            if(articleUrl!=null', '            Uri u=r.getUrl();\n            if(!r.isForMainFrame())return !"GET".equals(r.getMethod())||!ReaderComponents.isAttachmentFrame(u.toString());\n            if(articleUrl!=null')
edit(assets/'reader-page.html','</head>','''<style>
article .scip-reader-embed{margin:1em 0;border:1px solid var(--line);background:var(--paper)}.scip-reader-embed iframe{display:block;width:100%;height:clamp(440px,85vh,900px);border:0}.scip-reader-embed small{display:block;padding:6px 10px}article [hidden]{display:none!important}.scip-reader-component{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:1em 0;padding:11px 13px;border:1px solid var(--line);background:var(--paper);color:var(--soft);font-size:.86em}.scip-reader-component a{color:var(--accent)}.scip-reader-media{display:block;width:100%;margin:1em 0;background:var(--paper);border:1px solid var(--line);accent-color:var(--accent)}.scip-reader-tabs{margin:1.15em 0}.scip-reader-tabs-nav{list-style:none;display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0 0 8px}.scip-reader-tabs-nav button{padding:7px 10px;min-height:40px;background:var(--paper);color:var(--accent);font:inherit;border:1px solid var(--line);border-radius:4px}.scip-reader-tabs-nav button[aria-pressed=true]{font-weight:700;border-color:var(--accent);box-shadow:inset 0 -2px var(--accent)}.scip-reader-tabs-content{border-top:1px solid var(--line);padding-top:10px}article [id]{scroll-margin-top:12px}
</style></head>''')
subprocess.run(['node','--check',str(assets/'reader-components.js')],check=True)

# Serve only eligible GET subframes through the native attachment loader.
edit(root/'MainActivity.java', '            if(!r.isForMainFrame()&&ReaderComponents.isAttachmentFrame(r.getUrl().toString())&&!"GET".equals(r.getMethod()))return block();', '''            if(!r.isForMainFrame()&&ReaderComponents.isAttachmentFrame(r.getUrl().toString())){
                return "GET".equals(r.getMethod())?ReaderAttachment.load(r.getUrl().toString()):block();
            }''')
edit(assets/'reader-page.html','</head>','''<style>
.scip-reader-embed button{margin:8px 10px;padding:8px 12px;border:1px solid var(--line);border-radius:4px;background:var(--paper);color:var(--accent);font:inherit}
</style></head>''')
