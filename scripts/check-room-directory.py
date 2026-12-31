from pathlib import Path
import re,shutil,subprocess,tempfile,zipfile

with zipfile.ZipFile('app/build/outputs/apk/release/app-release-unsigned.apk') as apk:
    terminal=apk.read('assets/index.html').decode('utf-8')
terminal=re.sub(r'https://[^\s\x27\x22)]+\.woff2','data:font/woff2;base64,AA==',terminal)
check='''<output id="room-regression"></output><script>
(async()=>{
 const ok=(v,message)=>{if(!v)throw Error(message);};
 const tick=()=>new Promise(resolve=>setTimeout(resolve,0));
 const list=$('links'),nav=$('drawer'),page=$('library'),back=page.querySelector('.back');
 const data=JSON.parse($('room-catalog-data').textContent),routes=[];openWiki=(slug)=>routes.push(slug);
 $('skip').click();prefs.motion=false;apply();$('enter').click();
 for(const motion of [false,true]){
  prefs.motion=motion;apply();
  for(const [id,keys] of [['stories',['cn-original','translated','featured']],['top',['top-all','top-scp','top-tale','top-goi','top-month']]]){
   const count=keys.length;
   $('menu').click();nav.querySelector(`[data-page="${id}"]`).click();
   for(const a of nav.getAnimations())if(!(a instanceof CSSAnimation))a.finish();
   await tick();
   if(motion)$('room-skip').click();
   ok(!page.hidden&&page.dataset.directory==='categories'&&list.children.length===count,id+' categories');
   for(const [i,key] of keys.entries()){
    const n=routes.length;list.children[i].click();
    ok(page.dataset.directory==='entries'&&routes.length===n,id+' category jumped to article');
    const row=list.firstElementChild;await tick();
    ok(row===list.firstElementChild&&list.children.length===Math.min(data[key].length,40),id+' list count/stability');
    if(row){
     if(motion)ok(row.getAnimations().some(a=>a.effect.getTiming().duration===260),id+' missing row fly-in');
     if(id==='top')ok(row.textContent.includes('评分 '+data[key][0][2]),'missing official score');
     row.click();ok(routes.at(-1)===data[key][0][0],id+' wrong article route');
     if(data[key].length>40){list.nextElementSibling.click();ok(list.children.length===Math.min(data[key].length,80)&&list.firstElementChild===row,'pagination');}
    }
    back.click();ok(page.dataset.directory==='categories'&&list.children.length===count,id+' back to categories');
   }
   ok(!document.querySelector('main').inert&&!$('room-card-mask'),id+' stale overlay');
   back.click();$('skip').click();ok(page.hidden&&!$('home').hidden,id+' back to home');
  }
 }
 $('room-regression').textContent='PASS';
})().catch(e=>$('room-regression').textContent='FAIL '+e.message);
</script>'''
chrome=next((shutil.which(n) for n in ('google-chrome','chromium','chromium-browser') if shutil.which(n)),None)
assert chrome
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'test.html';p.write_text(terminal.replace('</body>',check+'</body>'),encoding='utf-8')
    run=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--window-size=480,900','--virtual-time-budget=4000','--dump-dom',p.as_uri()],capture_output=True,text=True,timeout=35,check=True)
    out=re.search(r'<output id="room-regression">([^<]*)</output>',run.stdout)
    assert out and out[1]=='PASS',out[1] if out else run.stderr[-1000:]
print('Packaged terminal: category hierarchy, real rows, scores, pagination, motion and layered back verified')
