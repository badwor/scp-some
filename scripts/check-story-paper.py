from pathlib import Path
import json, re, shutil, subprocess, tempfile, zipfile

with zipfile.ZipFile('app/build/outputs/apk/release/app-release-unsigned.apk') as apk:
    terminal = apk.read('assets/index.html').decode('utf-8')
rooms = json.loads(re.search(r'<script id="room-catalog-data"(?: data-updated-at="[0-9]+")? type="application/json">(.*?)</script>', terminal, re.S)[1])
counts = {key: sum(len(row)>3 and bool(row[3]) for row in rooms[key]) for key in ('cn-original','translated','featured','top-tale')}
assert any(row[0]=='prize' and len(row)>3 and '愿望' in row[3] and 'Chishiro' not in row[3] for row in rooms['featured']), 'featured sample has no official blurb'
print('Packaged official story blurbs:', counts, flush=True)
terminal = re.sub(r'https://[^\s\x27\x22)]+\.woff2','data:font/woff2;base64,AA==',terminal)
check = '''<output id="paper-regression"></output><script>
(async()=>{
 const ok=(v,m)=>{if(!v)throw Error(m);};
 const data=JSON.parse($('room-catalog-data').textContent), list=$('links'), nav=$('drawer'), back=$('library').querySelector('.back');
 const stage=$('story-paper'), pile=stage.firstElementChild, main=document.querySelector('main'), calls=[], done=[];
 const bridge={openStory:(...args)=>calls.push(['story',...args]),storyPaperDone:t=>done.push(t)};
 openWiki=(...args)=>calls.push(['wiki',...args]);
 $('skip').click();prefs.motion=false;apply();$('enter').click();
 for(const [id,keys] of [['stories',['cn-original','translated','featured']],['top',['top-all','top-scp','top-tale','top-goi','top-month']]]){
   $('menu').click();nav.querySelector(`[data-page="${id}"]`).click();
   await new Promise(resolve=>setTimeout(resolve,0));
   for(const [i,key] of keys.entries()){
     list.children[i].click();
     let index=key==='featured'?data[key].findIndex(r=>r[0]==='prize'):0;
     while(index>=list.children.length && list.children.length<data[key].length)list.nextElementSibling.click();
     if(data[key].length){
       const [slug,title,,desc]=data[key][index];
       const before=calls.length;window.ScipOnline=bridge;try{list.children[index].click();}finally{delete window.ScipOnline;}
       const expected=id==='stories'||key==='top-tale'?['story',slug,title,desc||'']:['wiki',slug,title];
       ok(calls.length===before+1&&JSON.stringify(calls.at(-1))===JSON.stringify(expected),'wrong bridge or metadata: '+key);
     }
     back.click();
   }
   back.click();$('skip').click();
 }
 ok(!__storyPaperStart(1,'标题','简介')&&stage.hidden&&!main.inert,'disabled motion started an overlay');
 prefs.motion=true;apply();window.ScipOnline=bridge;
 const delay=window.setTimeout, cancel=window.clearTimeout;
 let next=100000;const timers=new Map();
 window.setTimeout=(fn,ms,...args)=>{if(![435,600,2200].includes(ms))return delay(fn,ms,...args);const id=++next;timers.set(id,{ms,fn:()=>fn(...args)});return id;};
 window.clearTimeout=id=>{if(id>100000)timers.delete(id);else cancel(id);};
 const step=ms=>{const jobs=[...timers].filter(([,v])=>v.ms===ms);ok(jobs.length===1,'unexpected paper timer: '+ms);const [id,job]=jobs[0];timers.delete(id);job.fn();};
 const [slug,title,,desc]=data.featured.find(r=>r[0]==='prize');
 async function testReady(token,slow){
   ok(__storyPaperStart(token,title,desc)&&!stage.hidden&&main.inert,'paper did not open');
   const card=pile.lastElementChild;
   const keys=card.getAnimations()[0].effect.getKeyframes();
   ok(keys[0].transform.includes('translate3d')&&keys[0].transform.includes('rotateY')&&card.offsetWidth<innerWidth&&card.offsetHeight<innerHeight,'missing right-corner 3D entrance or margins');
   if(slow){for(let j=0;j<4;j++)step(435);ok(pile.children.length===3&&!pile.querySelector('[data-final]')&&done.length===token-2,'loading did not keep stacking');}
   ok(!__storyPaperReady(token+100,'stale')&&__storyPaperReady(token,title)&&!pile.querySelector('[data-final]'),'ready skipped cadence or accepted stale token');
   step(435);
   const final=pile.lastElementChild;
   ok(final.dataset.final==='true'&&final.querySelector('strong').textContent===title&&final.querySelector('p').textContent===desc,'terminal sheet did not show official metadata');
   final.getAnimations()[0].finish();await Promise.resolve();
   step(600);
   const zoom=final.getAnimations().find(a=>a.effect.getKeyframes().some(k=>k.filter==='blur(7px)'));
   const cover=zoom&&Number(zoom.effect.getKeyframes().at(-1).transform.match(/scale[(]([0-9.]+)[)]/)[1]);
   ok(cover>1&&cover*final.offsetWidth>=innerWidth&&cover*final.offsetHeight>=innerHeight,'final sheet does not cover viewport');
   zoom.finish();await Promise.resolve();
   ok(done.at(-1)===token&&done.filter(t=>t===token).length===1&&!timers.size,'missing or duplicated handoff');
   __storyPaperClose();ok(stage.hidden&&!pile.children.length&&!main.inert,'completed overlay was not cleared');
 }
 try{
   await testReady(2,true);await testReady(3,false);
   ok(__storyPaperStart(4,title,'')&&__storyPaperClose()&&!__storyPaperReady(4,title)&&!timers.size,'quick return left a pending story');
   ok(__storyPaperStart(5,title,'')&&__storyPaperReady(5,title),'could not reopen after return');
   step(435);ok(pile.lastElementChild.querySelector('p').textContent==='官网目录未附简介。','missing blurb fallback');
   ok(__storyPaperClose()&&stage.hidden&&!main.inert&&!timers.size,'cleanup during final sheet failed');
   await Promise.resolve();ok(done.join(',')==='2,3','canceled story sent a handoff');
 }finally{window.setTimeout=delay;window.clearTimeout=cancel;delete window.ScipOnline;}
 $('paper-regression').textContent='PASS';
})().catch(e=>$('paper-regression').textContent='FAIL '+e.stack);
</script>'''
chrome = next((shutil.which(n) for n in ('google-chrome','chromium','chromium-browser') if shutil.which(n)), None)
assert chrome
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp)/'paper.html'
    page.write_text(terminal.replace('</body>',check+'</body>'),encoding='utf-8')
    run = subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--window-size=480,900','--virtual-time-budget=4000','--dump-dom',page.as_uri()],capture_output=True,text=True,timeout=35,check=True)
    out = re.search(r'<output id="paper-regression">([^<]*)</output>',run.stdout)
    assert out and out[1]=='PASS', out[1] if out else run.stderr[-1500:]
print('Packaged story paper: bridge routing, data, cadence, fullscreen handoff, cancellation, and disabled motion verified in Chrome')
