from pathlib import Path
import re
import shutil
import subprocess
import tempfile

assets=Path('app/src/main/assets')
java=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
def read(p):return p.read_text(encoding='utf-8')
def write(p,s):p.write_text(s,encoding='utf-8')
def rep(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b,1)

g=Path('app/build.gradle')
s=rep(read(g),'versionCode 164','versionCode 165');write(g,rep(s,"versionName '0.9.74'","versionName '0.9.75'"))

h=Path('index.html');s=read(h)
i=s.index('<script>\n(function(){\n  var curve='); j=s.index('</script>',i)+len('</script>')
js=read(assets/'terminal-card-motion.js')
s=s[:i]+'<script>\n'+js+'</script>'+s[j:]
s=rep(s,'b.onclick=()=>openWiki(slug,label);',"if(mode==='library'&&['scp-series','scp-series-cn','joke-scps','scp-ex'].includes(slug))b.dataset.catalogSlug=slug;b.onclick=()=>openWiki(slug,label);")
s=rep(s,'if(window.ScipOnline&&window.ScipOnline.open)window.ScipOnline.open(data.url,id);','if(window.ScipOnline&&window.ScipOnline.open)window.__homeCardLaunch(id,()=>window.ScipOnline.open(data.url,id));')
write(h,s)

s=read(java)
s,n=re.subn(r'^ *runOnUiThread\(\(\)->terminal\.evaluateJavascript\("window\.__homeCardOpen.*$', '''            runOnUiThread(()->{
                if(isDestroyed()||terminal.getVisibility()!=View.VISIBLE||extracting)return;
                openReader(url,false);
            });''',s,flags=re.M);assert n==1
# The generated reader returns to the still-visible catalog on failure or fast Back, too.
s=rep(s,'show(catalog);message("");return;', 'show(catalog);catalog.evaluateJavascript("window.__catalogCardReturn?.()",null);message("");return;')
# A return from the native catalog uses the existing terminal-card return function.
anchor='        terminal.evaluateJavascript("(()=>{if(!$(\'boot\').hidden)'
i=s.index(anchor); j=s.index('\n    }',i)
s=s[:i]+'''        final int visit=session;
        terminal.evaluateJavascript("window.__homeCardCancel?.()===true",v->{
            if(isDestroyed()||visit!=session||extracting||terminal.getVisibility()!=View.VISIBLE||"true".equals(v))return;
'''+s[i:j].replace('        terminal.evaluateJavascript','            terminal.evaluateJavascript',1).replace('if(!"true".equals(v))moveTaskToBack(true);','if(!"true".equals(result)&&visit==session&&terminal.getVisibility()==View.VISIBLE)moveTaskToBack(true);').replace('})()",v->{','})()",result->{')+'\n        });'+s[j:]
write(java,s)

p=assets/'catalog.html';s=read(p)
s=rep(s,'active=null;state.anim.forEach','active=null;clearTimeout(state.timer);state.anim.forEach')
s=rep(s,"if(!active||active.phase!=='opening')return false;", "if(!active||active.phase==='opened')return false;")
s=rep(s,"flight.finished.then(()=>{clear(state);state.card.focus({preventScroll:true});}).catch(()=>clear(state));", "const end=()=>{if(active!==state)return;clear(state);state.card.focus({preventScroll:true});};flight.finished.then(end,end);state.timer=setTimeout(end,duration+160);")
write(p,s)

p=assets/'alarm-warning.js';s=read(p)
s=rep(s,'    .alarm-warning>.alarm-light-mask{z-index:2}', '''    body:has(.alarm-warning){background:#000}
    .alarm-warning::before{content:'';position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse farthest-corner at center,transparent 30%,#0001 56%,#0005 79%,#000b 100%)}
    .alarm-warning>.alarm-light-mask{z-index:2}''')
s=rep(s,'      coneMask(shade,ctx,layer.clientWidth,layer.clientHeight,.60*ease(t,0,510),rising(t-1240));','      coneMask(shade,ctx,layer.clientWidth,layer.clientHeight,.60+.13*fade,rising(t-1240));')
s=rep(s,'timer=setTimeout(finish,3800);frame=requestAnimationFrame(paint);','timer=setTimeout(finish,3800);paint(start);')
write(p,s)

# Run the actual transition functions against repeated clicks, delayed routing and interrupted returns.
fixture='''<!doctype html><meta charset="utf-8"><body class="motion"><main><button id="latest">首页</button><div id="links"><button data-catalog-slug="scp-series">目录</button></div></main><output></output><script>let routes=0;function openWiki(){routes++}</script><script>'''+js+'''</script><script>
(async()=>{
 const assert=(v,msg)=>{if(!v)throw Error(msg)},wait=ms=>new Promise(r=>setTimeout(r,ms)),home=document.getElementById('latest'),category=document.querySelector('[data-catalog-slug]');
 const clean=()=>!document.querySelector('.home-card-mask')&&!document.querySelector('main').inert;
 window.__homeCardLaunch('latest',()=>routes++);window.__homeCardLaunch('latest',()=>routes++);
 assert(document.querySelectorAll('.home-card-mask').length===1,'stacked mask');assert(window.__homeCardCancel(),'not cancellable');
 await wait(230);assert(routes===0&&clean(),'stale route or overlay');
 category.click();await wait(560);assert(routes===1,'category route');
 window.__homeCardReturn();window.__homeCardReturn();assert(window.__homeCardCancel()&&clean(),'interrupted return');
 window.__homeCardLaunch('latest',()=>routes++);await wait(220);window.__homeCardReturn();await wait(720);
 assert(routes===2&&clean(),'normal return cleanup');document.querySelector('output').textContent='PASS card lifecycle';
})().catch(e=>document.querySelector('output').textContent='FAIL '+e.message);
</script>'''
chrome=next((shutil.which(x) for x in ('google-chrome','chromium','chromium-browser') if shutil.which(x)),None)
assert chrome
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'check.html';write(p,fixture)
    out=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--virtual-time-budget=2200','--dump-dom',p.as_uri()],capture_output=True,text=True,timeout=45,check=True).stdout
    result=re.search(r'<output>([^<]*)</output>',out)
    assert result and result.group(1)=='PASS card lifecycle',result.group(1) if result else 'missing result'
print('Chrome: repeated taps, category routing, cancelled delivery, interrupted and completed returns verified')
