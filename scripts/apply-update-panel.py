from pathlib import Path


def edit(path, old, new):
    s=path.read_text(encoding='utf-8')
    assert s.count(old)==1,(path,old)
    path.write_text(s.replace(old,new,1),encoding='utf-8')

panel='''<div class="block" id="release-panel" aria-labelledby="release-heading">
<h3 id="release-heading">版本与更新</h3>
<p id="release-version">SCIP-NET · 正在读取版本</p>
<p>WebView：<span id="release-webview">正在读取</span></p>
<button type="button" id="check-release">检查更新</button>
<a id="open-release" href="https://github.com/badwor/scp-some/releases">GitHub Release ↗</a>
<small id="release-status" role="status" aria-live="polite">仅在手动检查时联网，不自动下载。</small>
</div>
'''
edit(Path('index.html'),'<div class="block" id="author-info"',panel+'<div class="block" id="author-info"')
r=Path('app/src/main/assets/reading-rooms.js')
with r.open('a',encoding='utf-8') as f:f.write('''
;(()=>{
 const button=$('check-release'),status=$('release-status');let timer;
 document.head.append(el('style','#release-panel p{margin:8px 0;font-size:13px;overflow-wrap:anywhere}#release-panel a,#release-status{display:block;margin-top:8px}'));
 window.__scipBuildInfo=info=>{
   $('release-version').textContent='SCIP-NET '+info.versionName+' · 构建 '+info.versionCode;
   $('release-webview').textContent=info.webview||'无法读取';
 };
 window.__scipUpdateResult=text=>{clearTimeout(timer);button.disabled=false;status.textContent=text;};
 button.onclick=()=>{
   if(button.disabled)return;
   if(!window.ScipOnline?.checkRelease){window.__scipUpdateResult('当前环境不支持检查更新。');return;}
   button.disabled=true;status.textContent='正在检查 GitHub Release…';
   timer=setTimeout(()=>window.__scipUpdateResult('检查超时，请稍后重试。'),18000);
   window.ScipOnline.checkRelease();
 };
 if(window.ScipOnline?.showBuildInfo)window.ScipOnline.showBuildInfo();
})();
''')
p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p,'    final class HomeOnlineBridge {','''    private boolean checkingRelease;
    private String installedVersion(){
        try{return getPackageManager().getPackageInfo(getPackageName(),0).versionName;}
        catch(android.content.pm.PackageManager.NameNotFoundException e){return "";}
    }
    final class HomeOnlineBridge {
        @JavascriptInterface public void showBuildInfo(){runOnUiThread(()->{
            if(isDestroyed()||!HOME.equals(terminal.getUrl()))return;
            try{
                android.content.pm.PackageInfo app=getPackageManager().getPackageInfo(getPackageName(),0);
                android.content.pm.PackageInfo engine=WebView.getCurrentWebViewPackage();
                JSONObject info=new JSONObject().put("versionName",app.versionName).put("versionCode",app.versionCode)
                    .put("webview",engine==null?"":engine.versionName);
                terminal.evaluateJavascript("window.__scipBuildInfo?.("+info+")",null);
            }catch(android.content.pm.PackageManager.NameNotFoundException | org.json.JSONException e){
                terminal.evaluateJavascript("window.__scipBuildInfo?.({versionName:'未知',versionCode:'—'})",null);
            }
        });}
        @JavascriptInterface public void checkRelease(){runOnUiThread(()->{
            if(isDestroyed()||isFinishing()||checkingRelease||!HOME.equals(terminal.getUrl()))return;
            checkingRelease=true;
            final String installed=installedVersion();
            new Thread(()->{
                String status;
                try{status=ReleaseUpdates.check(installed);}catch(Exception e){status="暂时无法检查更新。请检查网络，或打开 GitHub Release。";}
                final String text=status;
                runOnUiThread(()->{
                    checkingRelease=false;
                    if(!isDestroyed()&&!isFinishing()&&HOME.equals(terminal.getUrl()))terminal.evaluateJavascript("window.__scipUpdateResult?.("+JSONObject.quote(text)+")",null);
                });
            },"release-check").start();
        });}''')
edit(p,'            String dest=r.getUrl().toString();','''            String dest=r.getUrl().toString();
            if(ReleaseUpdates.PAGE.equals(dest)){openAuthorLink(dest);return true;}''')
t=Path('scripts/check-room-directory.py')
mark=" $('room-regression').textContent='PASS';"
edit(t,mark,''' ok($('release-panel').nextElementSibling===$('author-info'),'update panel displaced author footer');
 window.__scipBuildInfo({versionName:'0.9.89',versionCode:179,webview:'123.4'});
 ok($('release-version').textContent.includes('0.9.89')&&$('release-version').textContent.includes('179')&&$('release-webview').textContent==='123.4','build info display');
 let checks=0;window.ScipOnline={checkRelease(){checks++;}};
 ok(checks===0,'automatic update check');
 $('check-release').click();$('check-release').click();ok(checks===1&&$('check-release').disabled,'manual check busy state');
 window.__scipUpdateResult('没有发现更新的公开版本。');
 ok(!$('check-release').disabled&&$('release-status').textContent.includes('没有发现'),'manual check result');
 delete window.ScipOnline;
'''+mark)
