from pathlib import Path
import re
import shutil
import subprocess
import tempfile

p=Path('app/src/main/assets/anomaly-events.js')
subprocess.run(['node','--check',str(p)],check=True)
subprocess.run(['python3','scripts/check-anomaly-browser.py'],check=True)
g=Path('app/build.gradle');s=g.read_text(encoding='utf-8')
s=re.sub(r'versionCode \d+', 'versionCode 164', s, count=1)
s=re.sub(r"versionName '[^']+'", "versionName '0.9.74'", s, count=1)
assert 'versionCode 164\n' in s and "versionName '0.9.74'" in s
g.write_text(s,encoding='utf-8')
for file,old,new in [('index.html','本地演示 / 模拟权限','终端 / 模拟权限'),('app/src/main/assets/command-terminal.js','仅支持本地演示命令','仅支持模拟终端命令')]:
    p=Path(file);p.write_text(p.read_text(encoding='utf-8').replace(old,new),encoding='utf-8')

assets=Path('app/src/main/assets')
catalog=assets/'catalog.html'
for p in (Path('index.html'),catalog,assets/'reader-page.html'):
    s=p.read_text(encoding='utf-8')
    css='*{-webkit-tap-highlight-color:transparent}'
    if css not in s:
        assert '</head>' in s
        s=s.replace('</head>','<style>'+css+'</style></head>',1)
    p.write_text(s,encoding='utf-8')

css='''
#list{border-top:0;display:grid;gap:8px}
#list .entry{border:1px solid var(--scip-edge,#34574a);background:color-mix(in srgb,var(--scip-bg,#081310),white 4%);border-radius:8px;padding:12px;min-height:50px}
#list .entry:active{border-color:var(--scip-ink,#9ef2c6)}
.catalog-card-mask{position:fixed;z-index:2147483646;box-sizing:border-box;pointer-events:none;background:color-mix(in srgb,var(--scip-bg,#081310),white 4%);border:1px solid var(--scip-edge,#34574a);box-shadow:0 12px 38px #0009}
'''
js=r'''(() => {
  'use strict';
  const list=document.getElementById('list'), main=document.querySelector('main');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const settings=()=>{try{return JSON.parse(localStorage.getItem('cn07-settings')||'{}')||{};}catch(_){return {};}};
  const canAnimate=()=>settings().motion!==false&&!reduced.matches&&typeof main.animate==='function';
  const duration=520, easing='cubic-bezier(.16,.86,.24,1)';
  const normal={transform:'scale(1)',filter:'brightness(1)',opacity:1};
  const dim={transform:'scale(.94)',filter:'brightness(.22)',opacity:.35};
  let active=null;
  const full=()=>({left:'0px',top:'0px',width:innerWidth+'px',height:innerHeight+'px',borderRadius:'0px'});
  const bounds=card=>{const r=card.getBoundingClientRect();return {left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:getComputedStyle(card).borderRadius};};
  const animate=(el,frames)=>el.animate(frames,{duration,easing,fill:'both'});
  function clear(state){
    if(active!==state)return;
    active=null;state.anim.forEach(a=>a.cancel());state.mask.remove();
    main.inert=false;main.style.transformOrigin=state.origin;
  }
  list.addEventListener('click',e=>{
    const card=e.target.closest('a.entry');
    if(!card||e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    if(active){e.preventDefault();return;}
    if(!canAnimate())return;
    e.preventDefault();
    const mask=document.createElement('div');mask.className='catalog-card-mask';mask.setAttribute('aria-hidden','true');
    const start=bounds(card);
    Object.assign(mask.style,start);document.body.append(mask);
    const state={mask,card,url:card.href,start,origin:main.style.transformOrigin,anim:[],phase:'opening'};active=state;
    main.style.transformOrigin='50% '+(scrollY+innerHeight/2-main.offsetTop)+'px';main.inert=true;
    try{
      const flight=animate(mask,[start,full()]);state.anim=[flight,animate(main,[normal,dim])];
      flight.finished.then(()=>{if(active!==state||state.phase!=='opening')return;state.phase='opened';location.assign(state.url);}).catch(()=>clear(state));
    }catch(_){clear(state);location.assign(state.url);}
  });
  window.__catalogCardCancel=()=>{
    if(!active||active.phase!=='opening')return false;
    clear(active);return true;
  };
  window.__catalogCardReturn=()=>{
    const state=active;if(!state||state.phase!=='opened')return;
    if(!canAnimate()||!state.card.isConnected){clear(state);return;}
    state.phase='returning';
    state.anim.forEach(a=>a.cancel());Object.assign(state.mask.style,full());
    try{
      const flight=animate(state.mask,[full(),bounds(state.card)]);state.anim=[flight,animate(main,[dim,normal])];
      flight.finished.then(()=>{clear(state);state.card.focus({preventScroll:true});}).catch(()=>clear(state));
    }catch(_){clear(state);}
  };
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&window.__catalogCardCancel())e.preventDefault();});
})();
'''
s=catalog.read_text(encoding='utf-8')
if 'window.__catalogCardReturn' not in s:
    assert '</body>' in s
    s=s.replace('</body>','<style>'+css+'</style><script>'+js+'</script></body>',1)
    catalog.write_text(s,encoding='utf-8')

# Dispatch the reverse transition only when returning from the article/loading route.
# These anchors remain present after the reader build patch is applied.
p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java');s=p.read_text(encoding='utf-8')
a='void show(WebView w){'; b='if(w!=reader)bar.setVisibility(View.GONE);}'
if 'window.__catalogCardReturn' not in s:
    assert s.count(a)==s.count(b)==1
    s=s.replace(a,a+'boolean restoreCard=w==catalog&&catalog.getVisibility()!=View.VISIBLE; ',1)
    s=s.replace(b,b[:-1]+'if(restoreCard)catalog.evaluateJavascript("window.__catalogCardReturn?.()",null);}',1)
p.write_text(s,encoding='utf-8')
# The generated native reader is the authoritative back handler. Keep its logic,
# but give an in-flight catalog transition first refusal before leaving the list.
p=Path('scripts/apply-native-reader.py');s=p.read_text(encoding='utf-8')
a='if(extracting||article.getVisibility()==View.VISIBLE||catalog.getVisibility()==View.VISIBLE){readerBack();return;}'
if 'window.__catalogCardCancel' not in s:
    assert s.count(a)==1
    s=s.replace(a,'''if(extracting||article.getVisibility()==View.VISIBLE){readerBack();return;}
        if(catalog.getVisibility()==View.VISIBLE){
            final int visit=session;
            catalog.evaluateJavascript("window.__catalogCardCancel?.()===true",v->{if(!isDestroyed()&&visit==session&&!extracting&&catalog.getVisibility()==View.VISIBLE&&!"true".equals(v))readerBack();});return;
        }''',1)
p.write_text(s,encoding='utf-8')

# Verify the actual click handler and Web Animations in Chrome, without network.
fixture='''<!doctype html><meta charset="utf-8"><style>*{-webkit-tap-highlight-color:transparent}'''+css+'''</style><main><div id="list"><a class="entry" href="https://scp-wiki-cn.wikidot.com/scp-173">SCP-173</a></div></main><output id="test"></output><script>'''+js.replace('location.assign(state.url)','window.testUrl=state.url').replace('location.assign(state.url)','window.testUrl=state.url')+'''</script><script>
(async()=>{
  const output=document.querySelector('output'),card=document.querySelector('.entry'),main=document.querySelector('main');
  const wait=ms=>new Promise(r=>setTimeout(r,ms));
  const assert=(yes,msg)=>{if(!yes)throw Error(msg);};
  assert(getComputedStyle(card).webkitTapHighlightColor==='rgba(0, 0, 0, 0)','tap highlight');
  card.click();assert(main.inert&&document.querySelector('.catalog-card-mask'),'opening');
  assert(window.__catalogCardCancel()&&!main.inert&&!document.querySelector('.catalog-card-mask'),'cancel opening');
  await wait(30);card.click();
  await document.querySelector('.catalog-card-mask').getAnimations()[0].finished;
  assert(window.testUrl===card.href,'native navigation URL');
  window.__catalogCardReturn();
  await document.querySelector('.catalog-card-mask').getAnimations()[0].finished;
  assert(!main.inert&&!document.querySelector('.catalog-card-mask'),'return cleanup');
  output.textContent='PASS catalog card transition';
})().catch(e=>document.querySelector('output').textContent='FAIL '+e.message);
</script>'''
# Check the same WAAPI paths under a deterministic virtual clock by advancing each flight.
fixture=fixture.replace('await document.querySelector(\'.catalog-card-mask\').getAnimations()[0].finished;',"{const a=document.querySelector('.catalog-card-mask').getAnimations()[0];a.finish();await a.finished;}")
chrome=next((shutil.which(n) for n in ('google-chrome','chromium','chromium-browser') if shutil.which(n)),None)
assert chrome,'Chrome required'
with tempfile.TemporaryDirectory() as tmp:
    page=Path(tmp)/'catalog-test.html';page.write_text(fixture,encoding='utf-8')
    run=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--virtual-time-budget=1600','--dump-dom',page.as_uri()],capture_output=True,text=True,timeout=45,check=True)
    result=re.search(r'<output id="test">([^<]*)</output>',run.stdout)
    assert result and result.group(1)=='PASS catalog card transition',result.group(1) if result else run.stderr[-600:]
print('Chrome: catalog card opening, interruption, article route, reverse cleanup, and transparent tap highlight verified')
