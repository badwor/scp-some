from pathlib import Path
import re
import shutil
import subprocess
import tempfile

assets = Path('app/src/main/assets')

def edit(p, old, new):
    text = p.read_text(encoding='utf-8')
    assert text.count(old) == 1, (p, old)
    p.write_text(text.replace(old, new, 1), encoding='utf-8')

gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 165', 'versionCode 166')
edit(gradle, "versionName '0.9.75'", "versionName '0.9.76'")

main = Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(main, 'WebView w=new WebView(this);WebSettings s=w.getSettings();', 'WebView w=new WebView(this);w.setOverScrollMode(View.OVER_SCROLL_NEVER);WebSettings s=w.getSettings();')

home = Path('index.html')
edit(home, "if(arriving||id==='profile')transition(id,y)", "if(arriving||id==='profile'||id==='settings')transition(id,y)")
edit(home, "profile=kind==='profile',splash=home||profile,", "profile=kind==='profile',settings=kind==='settings',splash=home||profile||settings,")
edit(home, "title.textContent=profile?'PERSONNEL':'SCP CODE';", "title.textContent=profile?'PERSONNEL':settings?'SETTINGS':'SCP CODE';")
edit(home, "if(profile)$('caption').textContent=person.id+'  ·  LEVEL '+person.level;", "if(profile)$('caption').textContent=person.id+'  ·  LEVEL '+person.level;\n if(settings)$('caption').textContent='终端设置 / CONFIGURATION';")
edit(home, 'if(reveal&&!profile)printRows(', 'if(reveal&&!profile&&!settings)printRows(')

for page in (home, assets/'catalog.html', assets/'reader-page.html'):
    edit(page, '</head>', '<style>html,body{overscroll-behavior:none}</style></head>')

catalog = assets/'catalog.html'
css = '''
@media (prefers-reduced-motion: no-preference){
 #list .entry.catalog-row-enter{animation:catalog-row-fly-in 260ms cubic-bezier(.16,.86,.24,1) var(--row-delay,0ms) backwards}
 @keyframes catalog-row-fly-in{from{opacity:0;transform:translate3d(20px,9px,0)}to{opacity:1;transform:translate3d(0,0,0)}}
}
'''
rows = '''function flyCatalogRows(from){
  let motion=true;
  try{motion=JSON.parse(localStorage.getItem('cn07-settings')||'{}')?.motion!==false;}catch(_){ }
  if(!motion||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  let slot=0;
  Array.from($('list').children).slice(from).forEach(row=>{
    const r=row.getBoundingClientRect();
    if(!r.height||r.bottom<0||r.top>innerHeight+80)return;
    const delay=Math.min(slot++*37,295);
    row.style.setProperty('--row-delay',delay+'ms');
    row.classList.add('catalog-row-enter');
    row.addEventListener('animationend',e=>{if(e.animationName==='catalog-row-fly-in'){row.classList.remove('catalog-row-enter');row.style.removeProperty('--row-delay');}},{once:true});
  });
}
'''
edit(catalog, '</head>', '<style>'+css+'</style></head>')
edit(catalog, 'function render(){var range=', rows+'function render(from=0){var range=')
edit(catalog, "$('more').hidden=match.length<=limit;", "flyCatalogRows(from);$('more').hidden=match.length<=limit;")
edit(catalog, "$('more').onclick=function(){limit+=40;render()}", "$('more').onclick=function(){var from=limit;limit+=40;render(from)}")

# Check the real settings transition and row staggering in Chrome, with no upstream traffic.
chrome=next((shutil.which(n) for n in ('google-chrome','chromium','chromium-browser') if shutil.which(n)),None)
assert chrome,'Chrome required'
base=home.read_text(encoding='utf-8')
i=base.index('function mountWiki(');j=base.index("$('wikiHome').onclick",i)
base=base[:i]+"function openWiki(){}\n"+base[j:]
base=re.sub(r'https://[^\s\'\")]+\.woff2','data:font/woff2;base64,AA==',base)
base=base.replace('</body>', '''<output id="motion-test"></output><script>
try{
 $('skip').click();$('enter').click();$('skip').click();show('settings');
 if($('boot').hidden||$('settings').hidden||$('bootTitle').textContent!=='SETTINGS'||!$('loader').hidden)throw Error('settings splash missing');
 $('skip').click();if(!$('boot').hidden)throw Error('settings splash not cancellable');
 prefs.motion=false;show('home');show('settings');if(!$('boot').hidden)throw Error('motion toggle ignored');
 if(getComputedStyle(document.documentElement).overscrollBehaviorY!=='none')throw Error('overscroll CSS missing');
 $('motion-test').textContent='PASS';
}catch(e){document.getElementById('motion-test').textContent='FAIL '+e.message;}
</script></body>''')
list_fixture='''<!doctype html><meta charset="utf-8"><style>'''+css+'''</style><div id="list"><a class="entry">第一条</a><a class="entry">第二条</a><a class="entry">第三条</a></div><output id="motion-test"></output><script>const $=id=>document.getElementById(id);
'''+rows+'''
const list=Array.from($('list').children),delay=row=>getComputedStyle(row).animationDelay;
localStorage.removeItem('cn07-settings');flyCatalogRows(1);
const pass=!list[0].classList.contains('catalog-row-enter')&&delay(list[1])==='0s'&&delay(list[2])==='0.037s'&&getComputedStyle(list[2]).animationName==='catalog-row-fly-in';
list.forEach(row=>row.classList.remove('catalog-row-enter'));localStorage.setItem('cn07-settings','{"motion":false}');flyCatalogRows(0);
$('motion-test').textContent=pass&&!document.querySelector('.catalog-row-enter')?'PASS':'FAIL row stagger or motion setting';
</script>'''
with tempfile.TemporaryDirectory() as tmp:
    for name,html in [('settings',base),('rows',list_fixture)]:
        page=Path(tmp)/(name+'.html');page.write_text(html,encoding='utf-8')
        result=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--virtual-time-budget=1000','--dump-dom',page.as_uri()],capture_output=True,text=True,timeout=45,check=True)
        status=re.search(r'<output id="motion-test">([^<]*)</output>',result.stdout)
        assert status and status[1]=='PASS',(name,status[1] if status else result.stderr[-500:])
        print('Chrome motion check passed:',name)
