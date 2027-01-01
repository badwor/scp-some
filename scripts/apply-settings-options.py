from pathlib import Path

def edit(path, old, new):
    s=path.read_text(encoding='utf-8')
    assert s.count(old)==1,(path,old)
    path.write_text(s.replace(old,new,1),encoding='utf-8')

h=Path('index.html')
edit(h,'<h3>首页内容</h3>','''<h3>首页内容</h3>
<label class="setting">精选档案<input type="checkbox" id="showFeatured" role="switch"></label>
<label class="setting">首页标语<input type="checkbox" id="showTagline" role="switch"></label>
<label class="setting">动态站点地图<input type="checkbox" id="showMap" role="switch"></label>
<small>警报演练期间，地图会临时显示。</small>''')
edit(h,'<div class="block" id="author-info"','''<div class="block" id="reader-options">
<h3>正文阅读</h3>
<button type="button" id="open-reader-settings">调整字号与版心</button>
<small>和正文菜单共用同一份阅读设置。</small>
</div>
<div class="block" id="author-info"''')
edit(h,'const prefs={','const prefs={showFeatured:true,showTagline:true,showMap:true,')
edit(h,'function apply(){', '''function apply(){
 for(const [name,key] of [['featured','showFeatured'],['tagline','showTagline'],['map','showMap']])document.body.toggleAttribute('data-hide-'+name,prefs[key]===false);
''')
edit(h,'<div class="feed"><div class="row"><h3>精选档案', '<div class="feed" id="featuredBlock"><div class="row"><h3>精选档案')
edit(h,'</head>','''<style>
body[data-hide-featured] #featuredBlock,body[data-hide-tagline] #home-tagline,body[data-hide-map]:not(.alert) #site-map{display:none!important}
#reader-options button{margin:10px 0 6px}
</style></head>''')
edit(h,"function change(k,v){",'''$('open-reader-settings').onclick=()=>{
 if(window.ScipOnline?.openReaderSettings)window.ScipOnline.openReaderSettings();
 else $('prefStatus').textContent='正文排版请在安卓应用内调整。';
};
function change(k,v){''')

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p,'    final class HomeOnlineBridge {','''    final class HomeOnlineBridge {
        @JavascriptInterface public void openReaderSettings(){runOnUiThread(()->{
            if(isDestroyed()||isFinishing()||!homePageReady||extracting||terminal.getVisibility()!=View.VISIBLE||!HOME.equals(terminal.getUrl()))return;
            readerSettings();
        });}''')

t=Path('scripts/check-room-directory.py')
mark=" $('room-regression').textContent='PASS';"
edit(t,mark,''' show('settings');
 const controls=['showFeatured','showTagline','showMap'], targets=['featuredBlock','home-tagline','site-map'];
 for(let i=0;i<controls.length;i++){
   const input=$(controls[i]); input.checked=false;input.onchange();
   ok(getComputedStyle($(targets[i])).display==='none','home visibility '+controls[i]);
   ok(load(PREF,{})[controls[i]]===false,'preference not saved '+controls[i]);
 }
 document.body.classList.add('alert');ok(getComputedStyle($('site-map')).display!=='none','drill map must stay visible');
 document.body.classList.remove('alert');ok(getComputedStyle($('site-map')).display==='none','map preference not restored');
 controls.forEach(id=>{$(id).checked=true;$(id).onchange();});
 let dialog=0;window.ScipOnline={openReaderSettings(){dialog++;}};
 $('open-reader-settings').click();delete window.ScipOnline;
 ok(dialog===1&&$('settings').lastElementChild===$('author-info'),'reader settings bridge or author footer');
'''+mark)
