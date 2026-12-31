from pathlib import Path


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 169', 'versionCode 170')
edit(gradle, "versionName '0.9.79'", "versionName '0.9.80'")

rooms = Path('app/src/main/assets/reading-rooms.js')
# Do not let a generic tap on the fullscreen splash cancel the title animation.
edit(rooms, "    splash.onclick=()=>{clearRoomCard();finish();};", "    splash.onclick=e=>{if(e.target===skip){clearRoomCard();finish();}};")
# WAAPI finished promises are rejected when an unrelated page transition cancels an animation.
# Use onfinish plus a guarded fallback, and keep the rounded mask until the next route starts.
edit(rooms, '''            state.anim=[mask.animate([{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:getComputedStyle(card).borderRadius},{...full}],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'}),main.animate([{opacity:1,transform:'scale(1)'},{opacity:.35,transform:'scale(.94)'}],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'})];
            state.anim[0].finished.then(()=>{if(roomCard!==state)return;showRoomLoading(library.dataset.room,520);state.timer=setTimeout(()=>{if(roomCard!==state)return;roomCard=null;main.inert=false;state.mask.remove();action.call(card,event);},560);},()=>clearRoomCard());''', '''            state.anim=[mask.animate([{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:getComputedStyle(card).borderRadius},{...full}],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'}),main.animate([{opacity:1,transform:'scale(1)'},{opacity:.35,transform:'scale(.94)'}],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'})];
            let opened=false;
            const continueRoute=()=>{if(opened||roomCard!==state)return;opened=true;mask.style.left='0px';mask.style.top='0px';mask.style.width='100vw';mask.style.height='100vh';mask.style.borderRadius='0px';showRoomLoading(library.dataset.room,520);state.timer=setTimeout(()=>{if(roomCard!==state)return;roomCard=null;state.anim.forEach(a=>a.cancel());main.style.opacity='';main.style.transform='';main.inert=false;state.mask.remove();action.call(card,event);},560);};
            state.anim[0].onfinish=continueRoute;state.timer=setTimeout(continueRoute,620);''')
# Make the room title handoff deterministic too. The fallback timer remains the safety net.
edit(rooms, '        a.finished.then(()=>end(true),()=>end());', '        a.onfinish=()=>end(true);')

workflow = Path('.github/workflows/android-signed.yml')
text = workflow.read_text(encoding='utf-8')
text = text.replace('          python3 scripts/apply-room-card-motion.py\n', '          python3 scripts/apply-room-card-motion.py\n          python3 scripts/apply-room-animation-fix.py\n', 1)
text = text.replace("versionCode='169' versionName='0.9.79'", "versionCode='170' versionName='0.9.80'", 1)
workflow.write_text(text, encoding='utf-8')

assert 'a.onfinish=()=>end(true)' in rooms.read_text(encoding='utf-8')
print('Room animation fix check: title and rounded-card transitions cannot vanish from rejected WAAPI promises')
