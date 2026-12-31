from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

with zipfile.ZipFile('app/build/outputs/apk/release/app-release-unsigned.apk') as apk:
    terminal = apk.read('assets/index.html').decode('utf-8')
terminal = re.sub(r'https://[^\s\x27\x22)]+\.woff2', 'data:font/woff2;base64,AA==', terminal)
check = '''<output id="room-regression"></output><script>
(async()=>{
  const assert=(ok,msg)=>{if(!ok)throw Error(msg);};
  const tick=()=>new Promise(resolve=>setTimeout(resolve,0));
  $('skip').click();prefs.motion=false;apply();$('enter').click();
  const list=$('links'),nav=$('drawer'),page=$('library');
  let clicks=[],changes=0;openWiki=(slug)=>clicks.push(slug);
  const observer=new MutationObserver(records=>{changes+=records.length;});
  observer.observe(list,{childList:true});
  for(const motion of [false,true]){
    prefs.motion=motion;apply();
    for(const [id,count,slug] of [['stories',2,'30days'],['top',5,'scp-cn-2000']]){
      const before=changes;
      $('menu').click();nav.querySelector(`[data-page="${id}"]`).click();
      for(const a of nav.getAnimations())if(!(a instanceof CSSAnimation))a.finish();
      await tick();
      assert(!nav.open&&!page.hidden&&page.dataset.room===id,id+' drawer route');
      if(motion){
        assert(!$('room-splash').hidden,id+' title');
        $('room-skip').click();
      }
      const first=list.firstElementChild;
      await tick();await tick();
      assert(first===list.firstElementChild&&list.children.length===count,id+' directory rebuilt after entry');
      assert(changes-before<=count+3,id+' recursive changes');
      assert($('room-splash').hidden&&$('room-loading').hidden&&!document.querySelector('main').inert&&!$('room-card-mask'),id+' stale overlay');
      first.click();assert(clicks.at(-1)===slug,id+' article route');
      page.querySelector('.back').click();$('skip').click();await tick();
      assert(page.hidden&&!$('home').hidden,id+' back');
    }
  }
  observer.disconnect();$('room-regression').textContent='PASS';
})().catch(e=>document.getElementById('room-regression').textContent='FAIL '+e.message);
</script>'''
assert terminal.count('</body>') == 1
chrome = next((shutil.which(n) for n in ('google-chrome','chromium','chromium-browser') if shutil.which(n)), None)
assert chrome, 'Chrome required'
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp)/'room-directory.html'
    page.write_text(terminal.replace('</body>', check+'</body>'), encoding='utf-8')
    result = subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--window-size=480,900','--virtual-time-budget=3000','--dump-dom',page.as_uri()],capture_output=True,text=True,timeout=30,check=True)
    output = re.search(r'<output id="room-regression">([^<]*)</output>',result.stdout)
    assert output and output[1]=='PASS', (output[1] if output else result.stderr[-1200:])
print('Packaged terminal: both drawer routes stay responsive, retain rows, dispatch the selected article and return home with motion on/off')
