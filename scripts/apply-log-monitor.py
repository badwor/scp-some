from pathlib import Path


def edit(path, old, new):
    text=path.read_text(encoding='utf-8')
    assert text.count(old)==1,(path,old)
    path.write_text(text.replace(old,new,1),encoding='utf-8')

html=Path('index.html')
assets=Path('app/src/main/assets')
s=html.read_text(encoding='utf-8')
start=s.index('<section class="page" id="logs" hidden>')
end=s.index('</section>',start)
old=s[start:end+len('</section>')]
start_content=old.index('<small>Logs are stored')
body=old[start_content:old.rindex('</section>')]
edit(html,old,'')
# Keep the monitor outside the main navigation tree, but before the inline scripts.
edit(html,'</footer></main>', '''</footer></main>
<div id="log-monitor" hidden>
 <div id="log-screen">
  <section id="logs" hidden role="dialog" aria-modal="true" aria-labelledby="log-monitor-title" tabindex="-1">
   <pre id="log-screen-cod" aria-hidden="true"></pre>
   <div id="log-monitor-progress" hidden aria-hidden="true"><i></i></div>
   <div id="log-screen-content" hidden>
    <div id="log-screen-titlebar"><div><span>SCIP-NET / OPERATIONS MONITOR</span><h2 id="log-monitor-title">操作日志</h2></div>
    <button type="button" id="log-monitor-close" class="plain">← 关闭</button></div>
    <div id="log-screen-scroll">'''+body+'''</div>
   </div>
  </section>
 </div>
</div>''')
edit(html,'</head>','<style>\n'+(assets/'log-monitor.css').read_text(encoding='utf-8')+'</style></head>')
r=assets/'reading-rooms.js'
edit(r,''' const originalShow=show;
 show=function(id,...args){
   const result=originalShow.call(this,id,...args);
   if(id==='logs')online()?.readOperationLog?.();
   return result;
 };
''','')
with r.open('a',encoding='utf-8') as f:f.write('\n'+(assets/'log-monitor.js').read_text(encoding='utf-8'))

anomaly=assets/'anomaly-events.js'
edit(anomaly,"document.body.classList.contains('starting')||", "document.body.classList.contains('starting')||document.body.classList.contains('log-monitor-moving')||")

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p,'    private static final int LOG_EXPORT=15;', '''    private static final int LOG_EXPORT=15;
    private static final java.util.concurrent.atomic.AtomicBoolean LOG_MONITOR_BOOTED=new java.util.concurrent.atomic.AtomicBoolean();''')
edit(p,'        @JavascriptInterface public void readOperationLog()', '''        @JavascriptInterface public boolean claimLogMonitorBoot(){return LOG_MONITOR_BOOTED.compareAndSet(false,true);}
        @JavascriptInterface public void readOperationLog()''')
edit(p,'if(window.__cancelRoomSplash?.())return true;', 'if(window.__scipLogMonitorBack?.())return true;if(window.__cancelRoomSplash?.())return true;')

t=Path('scripts/check-room-directory.py')
edit(t,"$('logs').lastElementChild.contains($('export-operation-log'))", "$('log-screen-scroll').lastElementChild.contains($('export-operation-log'))")
