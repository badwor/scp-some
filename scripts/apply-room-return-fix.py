from pathlib import Path
import re


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')

gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 170', 'versionCode 171')
edit(gradle, "versionName '0.9.80'", "versionName '0.9.81'")

rooms = Path('app/src/main/assets/reading-rooms.js')
edit(rooms, '''            const continueRoute=()=>{if(opened||roomCard!==state)return;opened=true;mask.style.left='0px';mask.style.top='0px';mask.style.width='100vw';mask.style.height='100vh';mask.style.borderRadius='0px';showRoomLoading(library.dataset.room,520);state.timer=setTimeout(()=>{if(roomCard!==state)return;roomCard=null;state.anim.forEach(a=>a.cancel());main.style.opacity='';main.style.transform='';main.inert=false;state.mask.remove();action.call(card,event);},560);};''', '''            const continueRoute=()=>{if(opened||roomCard!==state)return;opened=true;mask.style.left='0px';mask.style.top='0px';mask.style.width='100vw';mask.style.height='100vh';mask.style.borderRadius='0px';state.routed=true;window.__roomCardPending=true;showRoomLoading(library.dataset.room,0);state.timer=setTimeout(()=>{if(roomCard!==state)return;action.call(card,event);},560);};''')
edit(rooms, '''    window.__cancelRoomCard=clearRoomCard;
    splash.onclick=e=>{if(e.target===skip){clearRoomCard();finish();}};''', '''    window.__cancelRoomCard=clearRoomCard;
    window.__roomCardReturn=()=>{
        const state=roomCard;if(!state||!state.routed){window.__roomCardPending=false;stopRoomLoading();return false;}
        clearTimeout(state.timer);state.anim.forEach(a=>a.cancel());
        const r=state.card.getBoundingClientRect(),full={left:'0px',top:'0px',width:'100vw',height:'100vh',borderRadius:'0px'},start={left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:getComputedStyle(state.card).borderRadius};
        state.routed=false;window.__roomCardPending=false;mainInert(state,true);loading.hidden=true;
        try{const back=state.mask.animate([full,start],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'}),restore=document.querySelector('main').animate([{opacity:.35,transform:'scale(.94)'},{opacity:1,transform:'scale(1)'}],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'});state.anim=[back,restore];back.onfinish=()=>{if(roomCard!==state)return;roomCard=null;state.anim.forEach(a=>a.cancel());document.querySelector('main').style.opacity='';document.querySelector('main').style.transform='';mainInert(state,false);state.mask.remove();};return true;}catch(_){clearRoomCard();return false;}
    };
    splash.onclick=e=>{if(e.target===skip){clearRoomCard();finish();}};''')

main = Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=main.read_text(encoding='utf-8')
if 'window.__roomCardReturn' not in s:
    s,n=re.subn(r'(    void closeReader\(\)\{.*?)(\n    \})',r'\1\n        terminal.evaluateJavascript("if(window.__roomCardReturn)window.__roomCardReturn()",null);\2',s,count=1,flags=re.S)
    assert n==1,'Missing closeReader return hook'
    main.write_text(s,encoding='utf-8')

workflow = Path('.github/workflows/android-signed.yml')
text = workflow.read_text(encoding='utf-8')
text = text.replace('          python3 scripts/apply-room-animation-fix.py\n', '          python3 scripts/apply-room-animation-fix.py\n          python3 scripts/apply-room-return-fix.py\n', 1)
text = text.replace("versionCode='170' versionName='0.9.80'", "versionCode='171' versionName='0.9.81'", 1)
workflow.write_text(text, encoding='utf-8')

assert '__roomCardReturn' in rooms.read_text(encoding='utf-8')
print('Room return check: retain full-screen mask through article load and reverse it on native reader return')
