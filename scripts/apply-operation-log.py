from pathlib import Path


def edit(p, old, new):
    s=p.read_text(encoding='utf-8')
    assert s.count(old)==1,(p,old,s.count(old))
    p.write_text(s.replace(old,new,1),encoding='utf-8')

h=Path('index.html')
s=h.read_text(encoding='utf-8')
start=s.index('<div class="block" id="release-panel"');end=s.index('</div>',start)+6
panel=s[start:end];edit(h,panel,'');edit(h,'<div class="block" id="author-info"',panel+'\n<div class="block" id="author-info"')
edit(h,'<small>仅保留本次会话记录</small><ol id="history"></ol>', '''<small>Logs are stored on this device. Export to include the entire history.</small>
<pre id="history" role="log" aria-live="off"></pre>
<footer class="operation-log-export"><button type="button" id="export-operation-log">导出 .log</button>
<small id="log-export-status" role="status"></small></footer>''')
edit(h,'</head>', '''<style>
#history{font:12px/1.65 monospace;white-space:pre-wrap;overflow-wrap:anywhere;user-select:text;color:var(--ink)}.operation-log-export{margin-top:20px}.operation-log-export small{display:block;margin-top:6px}
</style></head>''')
edit(h,"function record(s){const li=document.createElement('li');li.textContent=now()+' '+s;$('history').prepend(li)}",'''function record(s,level='INFO'){
 if(window.ScipOnline?.appendOperationLog){window.ScipOnline.appendOperationLog(level,s);return;}
 const view=$('history');view.textContent=(view.textContent+new Date().toISOString()+' ['+level+'] '+s+'\\n').slice(-48000);
}''')
edit(h,"$('history').childElementCount+' 条记录'","'操作日志'")
edit(h,"$('history').replaceChildren();","record('terminal.disconnect');")
edit(h,"record('更新人员档案')","record('profile.save | saved='+persisted)")
edit(h,"record('请求中文分部 / '+label)","record('reader.request | slug='+slug)")
edit(h,"record('接入本地终端')","record('terminal.connect')")
edit(h,"record(on?'启动警报演练':'解除警报')","record('alarm.toggle | enabled='+on)")
edit(h,"function change(k,v){prefs[k]=v;apply();$('prefStatus').textContent=save(PREF,prefs)?", "function change(k,v){prefs[k]=v;apply();const saved=save(PREF,prefs);window.__scipLogSettings?.(k,v,saved);$('prefStatus').textContent=saved?")
edit(h," if(id==='profile'&&!$('profile').hidden)return;", " if(id==='profile'&&!$('profile').hidden)return;\n record('navigation.open | page='+id);")
assets=Path('app/src/main/assets')
edit(assets/'alarm-warning.js',"record(on?'启动警报演练':'解除警报')","record('alarm.toggle | enabled='+on)")
edit(assets/'anomaly-events.js',"record('随机异常事件 / '+label)","record('anomaly.effect | type='+id)")
edit(assets/'site-map.js',"record('结束警报演练')","record('alarm.drill_complete')")
edit(assets/'site-map.js',"record('演练阶段 / '+phases[step].label)","record('alarm.drill_step | index='+step)")
edit(assets/'command-terminal.js','    switch(cmd){', '''    if(typeof record==='function')record('terminal.command | name='+(['help','?','status','whoami','time','echo','archives','read','alarm','open','history','clear','cls','exit','quit'].includes(cmd)?cmd:'unknown'));
    switch(cmd){''')
r=assets/'reading-rooms.js'
edit(r,"   if(pending){pending=false;record('更新检查 / '+text);}","   if(pending){pending=false;record('updates.result_received');}")
edit(r,"timer=setTimeout(()=>window.__scipUpdateResult('检查超时，请稍后重试。'),18000);","timer=setTimeout(()=>{record('updates.ui_timeout','WARN');window.__scipUpdateResult('检查超时，请稍后重试。');},18000);")
edit(r,'        categoryY=window.scrollY;section={id,key,label};shown=0;', '''        categoryY=window.scrollY;section={id,key,label};shown=0;
        record('directory.open | type='+id+' key='+key+' rows='+(snapshot[key]?.length||0)+' source='+(labels[key]?'cached':'bundled'));''')
edit(r,'        }catch(e){/* Keep the last usable list. */}', '''        }catch(e){record('directory.refresh_failed | key='+key+' retained_rows='+(snapshot[key]?.length||0),'WARN');}''')
edit(r," tabs.forEach(button=>button.onclick=()=>{kind=button.dataset.archiveKind;render();});", " tabs.forEach(button=>button.onclick=()=>{kind=button.dataset.archiveKind;record('archive_shelf.select_tab | kind='+kind);render();});")
with r.open('a',encoding='utf-8') as f:f.write('\n'+(assets/'operation-log.js').read_text(encoding='utf-8'))

t=Path('scripts/check-room-directory.py')
edit(t," ok(!$('logs').hidden&&$('release-panel').parentElement===$('logs')&&!$('settings').contains($('release-panel')),'update panel not in operation log');", " ok(!$('logs').hidden&&$('settings').contains($('release-panel'))&&!$('logs').contains($('release-panel')),'update panel not in settings');\n ok($('logs').lastElementChild.contains($('export-operation-log')),'log export not at bottom');\n show('settings');")
edit(t," const previous=$('history').childElementCount;", " const previous=$('history').textContent.length;")
edit(t," ok($('history').childElementCount===previous+1&&$('history').firstElementChild.textContent.includes('更新检查 / 没有发现'),'update result missing from session log');", " ok($('history').textContent.slice(previous).includes('updates.result_received'),'update result missing from operation log');")

root=Path('app/src/main/java/cn/badwor/scip')
p=root/'MainActivity.java'
edit(p,'    final class HomeOnlineBridge {','''    private static final int LOG_EXPORT=15;
    private void logResult(String text){
        if(!isDestroyed()&&terminal!=null&&HOME.equals(terminal.getUrl())){
            terminal.evaluateJavascript("window.__scipLogExportResult?.("+JSONObject.quote(text)+");window.__scipLogRefresh?.()",null);
        }
    }
    final class HomeOnlineBridge {
        @JavascriptInterface public void appendOperationLog(String level,String line){
            if(line==null||line.length()>1000)return;
            runOnUiThread(()->{
                if(isDestroyed()||!HOME.equals(terminal.getUrl()))return;
                int delimiter=line.indexOf(" | ");
                String event=delimiter<0?line:line.substring(0,delimiter);
                if(!event.matches("[a-z][a-z0-9_.]{2,79}"))return;
                OperationLog.write("WARN".equals(level)?"WARN":"INFO",event,delimiter<0?"":line.substring(delimiter+3));
            });
        }
        @JavascriptInterface public void readOperationLog(){runOnUiThread(()->{
            if(isDestroyed()||!HOME.equals(terminal.getUrl()))return;
            OperationLog.run(()->{
                String preview;
                try{preview=OperationLog.preview();}catch(IOException e){preview="Unable to read the local operation log.";}
                final String text=preview;
                runOnUiThread(()->{if(!isDestroyed()&&HOME.equals(terminal.getUrl()))terminal.evaluateJavascript("window.__scipLogText?.("+JSONObject.quote(text)+")",null);});
            });
        });}
        @JavascriptInterface public void exportOperationLog(){runOnUiThread(()->{
            if(isDestroyed()||isFinishing()||!HOME.equals(terminal.getUrl()))return;
            OperationLog.info("log.export_requested","");
            try{startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType("text/plain").putExtra(Intent.EXTRA_TITLE,"SCIP-NET-"+System.currentTimeMillis()+".log"),LOG_EXPORT);}
            catch(RuntimeException e){OperationLog.warn("log.export_failed", "stage=picker error="+OperationLog.failure(e));logResult("Unable to open the Android file picker.");}
        });}''')
edit(p,'        library=new ReaderLibrary(this);','''        OperationLog.start(getFilesDir(),"version="+installedVersion()+" android_sdk="+android.os.Build.VERSION.SDK_INT);
        library=new ReaderLibrary(this);
        OperationLog.info("reader.settings_snapshot","font_px="+library.fontSize()+" max_width_px="+library.lineWidth());''')
edit(p,'            webViewUnavailable=true;notice(','''            OperationLog.warn("webview.init_failed","type="+e.getClass().getSimpleName());
            webViewUnavailable=true;notice(''')
edit(p,'                homePageReady=true;', '''                homePageReady=true;
                android.content.pm.PackageInfo engine=WebView.getCurrentWebViewPackage();
                OperationLog.info("terminal.ready","webview_version="+(engine==null?"unknown":engine.versionName));''')
edit(p,'@Override protected void onPause(){saveReading(false);super.onPause();}', '@Override protected void onPause(){OperationLog.info("app.pause", "");saveReading(false);super.onPause();}')
edit(p,'@Override protected void onResume(){super.onResume();if(!webViewUnavailable)syncTheme();}', '@Override protected void onResume(){super.onResume();OperationLog.info("app.resume", "");if(!webViewUnavailable)syncTheme();}')
edit(p,'@Override protected void onDestroy(){if(webViewUnavailable)', '@Override protected void onDestroy(){OperationLog.info("app.activity_destroyed","finishing="+isFinishing());if(webViewUnavailable)')
edit(p,'        if(code==PICK&&pending!=null)', '''        if(code==LOG_EXPORT){
            if(u==null){OperationLog.info("log.export_cancelled", "");logResult("Export cancelled.");return;}
            final Uri dest=u;
            OperationLog.run(()->{
                try(OutputStream out=getContentResolver().openOutputStream(dest,"wt")){
                    if(out==null)throw new IOException("missing output stream");
                    OperationLog.copy(out);
                }catch(IOException | RuntimeException e){
                    OperationLog.warn("log.export_failed","stage=write error="+OperationLog.failure(e));
                    runOnUiThread(()->logResult("Unable to save the log file."));return;
                }
                OperationLog.info("log.export_completed", "");
                runOnUiThread(()->logResult("Log exported."));
            });return;
        }
        if(code==PICK||code==SAVE||code==13||code==14)OperationLog.info("document.picker_result", "operation="+(code==PICK?"profile_image":code==SAVE?"profile_export":code==13?"backup_export":"backup_import")+" selected="+(u!=null));
        if(code==PICK&&pending!=null)''')
edit(p,'            checkingRelease=true;', '''            checkingRelease=true;
            OperationLog.info("updates.check_started","source=api.github.com");''')
edit(p,'try{status=ReleaseUpdates.check(installed);}catch(Exception e){status=', 'try{status=ReleaseUpdates.check(installed);}catch(Exception e){OperationLog.warn("updates.check_failed","error="+OperationLog.failure(e));status=')
edit(p,'    void menu(){\n        syncTheme();','    void menu(){\n        OperationLog.info("reader.menu_open", "");\n        syncTheme();')
edit(p,'applyReaderSettings();d.dismiss();','OperationLog.info("reader.settings_changed","font_px="+library.fontSize()+" max_width_px="+library.lineWidth());applyReaderSettings();d.dismiss();')
edit(p,'String.valueOf(System.currentTimeMillis()));notice((added?', 'String.valueOf(System.currentTimeMillis()));OperationLog.info("reader.library_changed","kind="+kind+" action="+(added?"add":"remove")+" target="+OperationLog.target(lastUrl));notice((added?')
edit(p,'catch(Exception e){notice("本地资料库已满");}', 'catch(Exception e){OperationLog.warn("reader.library_write_failed","kind="+kind+" error="+OperationLog.failure(e));notice("本地资料库已满");}')
edit(p,'        view.restoreProgress(progress);','        view.restoreProgress(progress);\n        OperationLog.info("reader.resume_position","target="+OperationLog.target(readingUrl)+" progress_basis_points="+progress);')
edit(p,'        exitTitle=title;exitDesc=desc;', '''        exitTitle=title;exitDesc=desc;
        OperationLog.info("reader.open","request="+token+" origin="+(catalogSource?"project_directory":"terminal")+" transition="+(LORE_COD.equals(desc)?"cod":title!=null?"paper":project(Uri.parse(url))?"lock":"default")+" target="+OperationLog.target(url));''')
edit(p,'                readingTitle=data.optString("title",url);','''                OperationLog.info("reader.html_generated","request="+token+" target="+OperationLog.target(url)+" chars="+html.length());
                readingTitle=data.optString("title",url);''')
edit(p,'        readingUrl=key;', '        readingUrl=key;\n        OperationLog.info("reader.visible","request="+request+" target="+OperationLog.target(key));')
edit(p,'    void readerBack(){','    void readerBack(){\n        OperationLog.info("reader.back","target="+OperationLog.target(lastUrl)+" loading="+extracting);')
edit(p,'    void closeReader(){session++;','    void closeReader(){OperationLog.info("reader.return_terminal","target="+OperationLog.target(lastUrl));session++;')
edit(p,'    void cancelArticle(){\n        saveReading(true);','''    void cancelArticle(){
        if(extracting&&articleFetch!=null)OperationLog.info("reader.request_cancelled","request="+request+" target="+OperationLog.target(lastUrl));
        saveReading(true);''')
s=p.read_text(encoding='utf-8'); begin=s.index('        if(terminal==null',s.index('    private void recordArticleFailure('));end=s.index('\n    }',begin)
edit(p,s[begin:end],'''        String reason=detail==null?"unknown":detail.contains("超时")?"timeout":detail.contains("DNS")?"dns":detail.contains("TLS")?"tls":detail.contains("正文节点")?"missing_content":detail.contains("安全校验")?"blocked_redirect":"fetch_parse_or_render_error";
        java.util.regex.Matcher http=java.util.regex.Pattern.compile("HTTP ([0-9]{3})").matcher(detail==null?"":detail);
        OperationLog.warn("reader.load_failed","request="+request+" target="+OperationLog.target(lastUrl)+" stage="+stage+" reason="+reason+(http.find()?" http_status="+http.group(1):""));''')
edit(p,'boolean ok=library.importData(new JSONObject(b.toString()));runOnUiThread', 'boolean ok=library.importData(new JSONObject(b.toString()));OperationLog.info("reader.backup_import_finished","valid="+ok);runOnUiThread')
edit(p,'if(out==null)throw new IOException();out.write(json.getBytes(StandardCharsets.UTF_8));}catch(Exception e){runOnUiThread(()->notice("备份保存失败"));return;}runOnUiThread(()->notice("阅读器备份已导出"));', 'if(out==null)throw new IOException();out.write(json.getBytes(StandardCharsets.UTF_8));}catch(Exception e){OperationLog.warn("reader.backup_export_failed","error="+OperationLog.failure(e));runOnUiThread(()->notice("备份保存失败"));return;}OperationLog.info("reader.backup_export_finished", "");runOnUiThread(()->notice("阅读器备份已导出"));')

p=root/'OnlineSources.java'
edit(p,'        boolean cn=kind.group(1)!=null;', '''        long started=OperationLog.now();String catalogTarget=WIKI+"/"+series;
        OperationLog.info("wiki.request_started","kind=project_directory target="+catalogTarget);
        boolean cn=kind.group(1)!=null;''')
edit(p,'if(c.getResponseCode()!=200)throw new IOException("catalog unavailable");', 'int status=c.getResponseCode();if(status!=200)throw new IOException("HTTP "+status);')
edit(p,'            return json(200,"OK",new JSONObject().put("rows",rows)', '            OperationLog.info("wiki.request_succeeded","kind=project_directory target="+catalogTarget+" http_status=200 rows="+rows.length()+OperationLog.elapsed(started));\n            return json(200,"OK",new JSONObject().put("rows",rows)')
edit(p,'        }catch(Exception e){return json(502,"Bad Gateway","{}");}', '        }catch(Exception e){OperationLog.warn("wiki.request_failed","kind=project_directory target="+catalogTarget+" error="+OperationLog.failure(e)+OperationLog.elapsed(started));return json(502,"Bad Gateway","{}");}')
edit(p,'        JSONObject out=new JSONObject();\n        try{', '''        JSONObject out=new JSONObject();
        long started=OperationLog.now();String context="kind="+(randomParagraph?"home_excerpt":"home_featured")+" target="+OperationLog.target("https://"+WIKI+"/"+slug);
        OperationLog.info("wiki.request_started",context);
        try{''')
edit(p,'.put("online",true);return out;', '.put("online",true);OperationLog.info("wiki.request_succeeded",context+" http_status=200 bytes="+html.length+OperationLog.elapsed(started));return out;')
edit(p,'        }catch(Exception e){try{out.put("online",false);}', '        }catch(Exception e){OperationLog.warn("wiki.request_failed",context+" error="+OperationLog.failure(e)+OperationLog.elapsed(started));try{out.put("online",false);}')
edit(p,'        URI source=URI.create(sourceUrl);\n        try{', '''        URI source=URI.create(sourceUrl);
        long started=OperationLog.now();String context="kind=article target="+OperationLog.target(sourceUrl);
        OperationLog.info("wiki.request_started",context);
        try{''')
edit(p,'                        target=next;continue;', '                        OperationLog.info("wiki.redirect",context+" http_status="+status+" next="+OperationLog.target(next.toString()));\n                        target=next;continue;')
edit(p,'            return new JSONObject().put("title",title.text())', '            OperationLog.info("wiki.request_succeeded",context+" http_status=200 body_chars="+cleaned.length()+OperationLog.elapsed(started));\n            return new JSONObject().put("title",title.text())')
edit(p,'}catch(java.net.SocketTimeoutException e){return articleError', '}catch(java.net.SocketTimeoutException e){OperationLog.warn("wiki.request_failed",context+" error=SocketTimeoutException"+OperationLog.elapsed(started));return articleError')
edit(p,'            android.util.Log.w("SCiP-Reader","Article request failed:', '            OperationLog.warn("wiki.request_failed",context+" error="+OperationLog.failure(e)+OperationLog.elapsed(started));\n            android.util.Log.w("SCiP-Reader","Article request failed:')
edit(p,'}catch(Exception e){android.util.Log.d("SCiP-Reader","Image native load:', '}catch(Exception e){OperationLog.warn("reader.image_native_failed","target="+OperationLog.target(r.getUrl().toString())+" error="+OperationLog.failure(e));android.util.Log.d("SCiP-Reader","Image native load:')

p=root/'RoomDirectory.java'
edit(p,'        if(path==null)return response(404,"Not Found","{}");','''        if(path==null)return response(404,"Not Found","{}");
        long started=OperationLog.now();String context="kind=room_directory key="+key+" target="+OperationLog.target(BASE+path);
        OperationLog.info("wiki.request_started",context);''')
edit(p,'if(conn.getResponseCode()!=200)throw new IOException("directory unavailable");','int status=conn.getResponseCode();if(status!=200)throw new IOException("HTTP "+status);')
edit(p,'            return response(200,"OK",','            OperationLog.info("wiki.request_succeeded",context+" http_status=200 rows="+rows.length()+OperationLog.elapsed(started));\n            return response(200,"OK",')
edit(p,'        }catch(Exception e){return response(502,"Bad Gateway","{}");}','        }catch(Exception e){OperationLog.warn("wiki.request_failed",context+" error="+OperationLog.failure(e)+OperationLog.elapsed(started));return response(502,"Bad Gateway","{}");}')

p=root/'ReleaseUpdates.java'
edit(p,'            if(c.getResponseCode()!=200)throw new IOException("release request failed");','            int http=c.getResponseCode();if(http!=200)throw new IOException("HTTP "+http);')
edit(p,'        if(best==null)return "没有找到可识别版本的公开 APK。可打开 GitHub Release 查看。";', '        if(best==null){OperationLog.info("updates.check_completed","result=no_public_apk http_status=200 installed="+installed);return "没有找到可识别版本的公开 APK。可打开 GitHub Release 查看。";}')
edit(p,'        if(compare(best,current)<=0)return', '''        OperationLog.info("updates.check_completed","http_status=200 installed="+installed+" latest="+best[0]+"."+best[1]+"."+best[2]+" prerelease="+testing+" result="+(compare(best,current)>0?"available":"up_to_date"));
        if(compare(best,current)<=0)return''')

p=root/'MainActivity.java'
edit(p,'    void applyTheme(String theme,boolean alert){','''    private String loggedTheme;
    private boolean loggedAlert;
    void applyTheme(String theme,boolean alert){
        if(!theme.equals(loggedTheme)||alert!=loggedAlert){
            loggedTheme=theme;loggedAlert=alert;
            OperationLog.info("settings.theme_applied","theme="+(theme.matches("green|blue|gold|gray")?theme:"unknown")+" alarm="+alert);
        }''')
edit(p,'{message("");show(catalog);catalog.loadUrl(s.endsWith("/cn")?CN:EN);}', '{OperationLog.info("directory.open","type=projects branch="+(s.endsWith("/cn")?"cn":"global"));message("");show(catalog);catalog.loadUrl(s.endsWith("/cn")?CN:EN);}')
edit(p,'catch(Exception e){runOnUiThread(()->notice("备份读取失败"));}', 'catch(Exception e){OperationLog.warn("reader.backup_import_failed","error="+OperationLog.failure(e));runOnUiThread(()->notice("备份读取失败"));}')
edit(p,'    void exportCard(){\n        if(png!=null)return;', '    void exportCard(){\n        if(png!=null)return;\n        OperationLog.info("profile.export_requested", "");')

p=root/'SpecialCatalog.java'
edit(p,'    static WebResourceResponse load(String name){','''    static WebResourceResponse load(String name){
        long started=OperationLog.now();String context="kind=special_directory target="+OperationLog.target("https://"+HOST+"/"+name);
        OperationLog.info("wiki.request_started",context);''')
edit(p,'if(conn.getResponseCode()!=200)throw new IOException("Unavailable");','int status=conn.getResponseCode();if(status!=200)throw new IOException("HTTP "+status);')
edit(p,'            return response(200,"OK",','            OperationLog.info("wiki.request_succeeded",context+" http_status=200 rows="+rows.length()+OperationLog.elapsed(started));\n            return response(200,"OK",')
edit(p,'        }catch(Exception e){return response(502,"Bad Gateway","{}");}', '        }catch(Exception e){OperationLog.warn("wiki.request_failed",context+" error="+OperationLog.failure(e)+OperationLog.elapsed(started));return response(502,"Bad Gateway","{}");}')
