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
edit(p,'"details","summary","figure"','"details","summary","ruby","rt","rp","figure"')
edit(p,'.addAttributes(":all","id").addAttributes("a","href")','.addAttributes(":all","id").addAttributes("div","class").addAttributes("ul","class").addAttributes("li","class").addAttributes("details","open").addAttributes("a","href")')
edit(root/'MainActivity.java','                if(imageHelp!=null)w.evaluateJavascript(imageHelp,null);','''                if(imageHelp!=null)w.evaluateJavascript(imageHelp,null);
                String components=TerminalArticle.asset(MainActivity.this,"reader-components.js");
                if(components!=null)w.evaluateJavascript(components,null);''')
edit(assets/'reader-page.html','</head>','''<style>
article [hidden]{display:none!important}.scip-reader-tabs{margin:1.15em 0}.scip-reader-tabs-nav{list-style:none;display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0 0 8px}.scip-reader-tabs-nav button{padding:7px 10px;min-height:40px;background:var(--paper);color:var(--accent);font:inherit;border:1px solid var(--line);border-radius:4px}.scip-reader-tabs-nav button[aria-pressed=true]{font-weight:700;border-color:var(--accent);box-shadow:inset 0 -2px var(--accent)}.scip-reader-tabs-content{border-top:1px solid var(--line);padding-top:10px}article [id]{scroll-margin-top:12px}
</style></head>''')
subprocess.run(['node','--check',str(assets/'reader-components.js')],check=True)
