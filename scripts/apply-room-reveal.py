from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 166', 'versionCode 167')
edit(gradle, "versionName '0.9.76'", "versionName '0.9.77'")

home = Path('index.html')
taglines = [
    'Safe 指容易收容，不代表可以放心摸。',
    '收容流程第一条：先确认你读的是最新版。',
    '欢迎接入 SCiP-NET。这里的离线状态不具有异常性质。',
    'O5 已读。没有回复也属于有效回复。',
    'D 级人员请核对工牌，别核对前任。',
    '如果档案里写着［数据删除］，请勿尝试手动补全。',
    '机动特遣队已经出发。会议纪要还在路上。',
    '记忆删除申请已批准。请记得来签字。',
    '模因警告：看到这行不算完成培训。',
    '今日休谟指数稳定。咖啡浓度另行监测。',
    '伦理委员会提醒：能做和该做是两份表。',
    'Thaumiel：有时候，得用一个异常关住另一个。',
    'Keter 不等于末日，只等于今晚有人加班。',
    '发现未登记的门？别替设施部省一张报修单。',
    '中文分部档案用 CN 编号，不是给异常加的后缀。',
    '测试日志里最短的一句话，往往最需要附件。',
    '请勿投喂站点打印机。它已经吃过一份报告了。',
    '基金会能收容异常，但暂时收容不了周一。',
    '安保问你听见什么时，「没有」和「不记得」请分开填。',
    '控制、收容、保护；按时交接也很重要。',
]
assert len(taglines) == len(set(taglines)) == 20
edit(home, '<p><span>本站地下三层已于一九九七年封闭。</span><span>如电梯在该层停靠，请勿为他人留门。</span></p>', '<p><span id="home-tagline"></span></p>')
pick = "$('home-tagline').textContent=homeTaglines[Math.floor(Math.random()*homeTaglines.length)];"
edit(home, "transition('boot');", 'const homeTaglines='+json.dumps(taglines, ensure_ascii=False)+';\n'+pick+"\ntransition('boot');")
edit(home, "const home=root===$('home'),animations=[]", "const home=root===$('home'),room=root===$('library'),animations=[]")
edit(home, " }else groups.push(...root.querySelectorAll('header,#gate > *,footer'));", """ }else if(room){
  for(const n of root.querySelectorAll('.back,#category,.room-mark,.room-intro p,#source,#lookup,#links > .room-shelf,#links > button,#online > small')){
   const b=n.getBoundingClientRect();if(b.height&&b.top<=innerHeight+40&&b.bottom>=0)groups.push(n);
  }
 }else groups.push(...root.querySelectorAll('header,#gate > *,footer'));""")
edit(home, 'duration:home?205:265', 'duration:(home||room)?205:265')

rooms = Path('app/src/main/assets/reading-rooms.js')
edit(rooms, '    let finish=()=>{};', "    let finish=()=>false;\n    window.__cancelRoomSplash=()=>finish();\n    reduced.addEventListener?.('change',()=>{if(reduced.matches)finish();});")
edit(rooms, "if(!document.body.classList.contains('motion')||matchMedia('(prefers-reduced-motion: reduce)').matches||!word.animate)return;", 'if(!canMove())return;')
edit(rooms, "        const main=document.querySelector('main'),animations=[];let timer;const previous=document.activeElement;\n        function end(){if(splash.hidden)return;splash.hidden=true;clearTimeout(timer);animations.forEach(a=>a.cancel());document.removeEventListener('keydown',key);main.inert=false;if(document.activeElement===document.body&&previous?.isConnected)previous.focus({preventScroll:true});}", """        const main=document.querySelector('main'),animations=[];let timer,done=false;
        const previous=document.activeElement,wasInert=main.inert;
        function end(reveal=false){
            if(done)return false;
            done=true;finish=()=>false;clearTimeout(timer);animations.forEach(a=>a.cancel());
            document.removeEventListener('keydown',key);splash.hidden=true;main.inert=wasInert;
            if(reveal&&!library.hidden&&library.dataset.room===id)printRows(library,34);
            if(document.activeElement===document.body&&previous?.isConnected)previous.focus({preventScroll:true});
            return true;
        }""")
edit(rooms, 'a.onfinish=end;', 'a.finished.then(()=>end(true),()=>end());')
main = Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(main, "terminal.evaluateJavascript(\"(()=>{if(!$('boot').hidden)", "terminal.evaluateJavascript(\"(()=>{if(window.__cancelRoomSplash?.())return true;if(!$('boot').hidden)")

# Cloud smoke test against the patched terminal and actual room entry handlers.
chrome = next((shutil.which(n) for n in ('google-chrome', 'chromium', 'chromium-browser') if shutil.which(n)), None)
assert chrome, 'Chrome required'
base = home.read_text(encoding='utf-8')
i = base.index('function mountWiki(')
j = base.index("$('wikiHome').onclick", i)
base = base[:i]+"function openWiki(){}\n"+base[j:]
base = re.sub(r'https://[^\s\'\")]+\.woff2', 'data:font/woff2;base64,AA==', base)
i = base.rindex('</script>')
base = base[:i]+'\n'+rooms.read_text(encoding='utf-8')+'\n'+base[i:]
fixture = '''<output id="entry-test"></output><script>
(async()=>{
 const check=(pass,msg)=>{if(!pass)throw Error(msg);};
 const tick=()=>Promise.resolve();
 const library=$('library'),main=document.querySelector('main'),splash=$('room-splash');
 const rows=()=>library.getAnimations({subtree:true}).filter(a=>!(a instanceof CSSAnimation));
 async function enterRoom(id){
   $('menu').click();drawer.querySelector(`[data-page="${id}"]`).click();
   for(const a of drawer.getAnimations())if(!(a instanceof CSSAnimation))a.finish();
   await tick();await tick();
   check(!drawer.open,'drawer did not close');
 }
 $('skip').click();prefs.motion=true;apply();$('enter').click();$('skip').click();
 const first=$('home-tagline').textContent;
 check(homeTaglines.length===20&&first===homeTaglines[__testPick],'initial offline tagline');
 for(const [id,title] of [['library','ARCHIVES'],['stories','TALES'],['top','TOP RATED']]){
   await enterRoom(id);
   check(!splash.hidden&&main.inert&&$('room-word').textContent===title&&rows().length===0,'title stage: '+id);
   $('room-word').getAnimations()[0].finish();await tick();
   const active=rows(),targets=active.map(a=>a.effect.target);
   check(splash.hidden&&!main.inert&&active.length>=4,'row reveal: '+id);
   check(targets[0].matches('.back')&&targets[1]===$('category')&&targets.some(n=>n.matches('#links > button')),'row order: '+id);
   check((id==='library'?targets.includes($('lookup')):targets.some(n=>n.matches('.room-mark'))),'room-specific rows: '+id);
   check(active.every((a,i)=>a.effect.getTiming().duration===205&&(!i||a.effect.getTiming().delay>active[i-1].effect.getTiming().delay)),'row timing: '+id);
   if(id==='library'){
     const homeButton=$('home').querySelector('.brand');
     for(const a of active)a.finish();await tick();await tick();await tick();
     check(rows().length===0&&homeButton.isConnected,'normal row cleanup');
   }else{
     window.dispatchEvent(new Event('pointerdown'));check(rows().length===0,'row interruption');
   }
 }
 await enterRoom('stories');$('room-skip').click();
 check(splash.hidden&&!main.inert&&rows().length===0,'skip cleanup');
 await enterRoom('top');check(window.__cancelRoomSplash()&&!window.__cancelRoomSplash(),'system back consumes title once');
 check(splash.hidden&&!main.inert&&rows().length===0,'back cleanup');
 await enterRoom('library');show('home');$('skip').click();await tick();
 check(splash.hidden&&!main.inert&&library.hidden,'interrupted by navigation');
 prefs.motion=false;apply();await enterRoom('top');
 check(splash.hidden&&!main.inert&&!library.hidden&&rows().length===0,'motion disabled');
 show('home');window.__onlineHomeApply(null,null);$('shuffle').click();
 check($('home-tagline').textContent===first&&$('random').disabled,'same-session tagline and offline excerpt');
 $('entry-test').textContent='PASS';
})().catch(e=>document.getElementById('entry-test').textContent='FAIL '+e.message);
</script>'''
with tempfile.TemporaryDirectory() as tmp:
    for slot, value in [(0, 0), (19, 0.999)]:
        page = Path(tmp)/f'room-{slot}.html'
        draw = f'const __testPick={slot},originalRng=Math.random;Math.random=()=>{value};\n'+pick+'\nMath.random=originalRng;'
        html = base.replace(pick, draw, 1).replace('</body>', fixture+'</body>', 1)
        page.write_text(html, encoding='utf-8')
        result = subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-gpu', '--window-size=480,960', '--virtual-time-budget=2200', '--dump-dom', page.as_uri()], capture_output=True, text=True, timeout=45, check=True)
        status = re.search(r'<output id="entry-test">([^<]*)</output>', result.stdout)
        assert status and status[1]=='PASS', (slot, status[1] if status else result.stderr[-600:])
print('Chrome: complete entry for ARCHIVES/TALES/TOP, skip/back/interruption, motion off and offline tagline lifecycle verified')
