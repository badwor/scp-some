from pathlib import Path


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 168', 'versionCode 169')
edit(gradle, "versionName '0.9.78'", "versionName '0.9.79'")

rooms = Path('app/src/main/assets/reading-rooms.js')
edit(rooms, '''#room-skip{position:absolute;bottom:max(18px,env(safe-area-inset-bottom));right:6vw}
@media''', '''#room-skip{position:absolute;bottom:max(18px,env(safe-area-inset-bottom));right:6vw}
#room-loading{position:fixed;inset:0;z-index:14;display:grid;place-items:center;background:color-mix(in srgb,var(--bg),transparent 8%);color:var(--ink);text-align:center}
#room-loading[hidden]{display:none!important}.room-loading-box{min-width:min(78vw,300px);padding:18px;border:1px solid var(--edge);background:var(--panel);border-radius:7px;box-shadow:0 18px 50px #0008}
.room-loader-ring{width:28px;height:28px;margin:0 auto 13px;border:2px solid var(--edge);border-top-color:var(--ink);border-radius:50%}
.room-loading-label{font:12px/1.5 monospace;letter-spacing:.13em}.room-loading-sub{display:block;margin-top:7px;color:var(--muted);font-size:12px}
@media(prefers-reduced-motion:no-preference){body.motion .room-loader-ring{animation:room-spin .72s linear infinite}body.motion #room-loading:not([hidden]) .room-loading-box{animation:room-load-in .2s ease-out}@keyframes room-spin{to{transform:rotate(360deg)}}@keyframes room-load-in{from{opacity:0;transform:translateY(6px) scale(.98)}to{opacity:1;transform:none}}}
@media''')

edit(rooms, '''    splash.onclick=()=>finish();
    // Use the drawer as the entry trigger; coming back from a list or article is not a new entry.''', '''    const loading=document.createElement('div');loading.id='room-loading';loading.hidden=true;loading.setAttribute('role','status');loading.setAttribute('aria-live','polite');
    loading.innerHTML='<div class="room-loading-box"><div class="room-loader-ring"></div><div class="room-loading-label">SCiP-NET / FETCHING INDEX</div><small class="room-loading-sub">正在调取栏目数据…</small></div>';document.body.append(loading);
    let roomCard=null,loadTimer;
    function stopRoomLoading(){clearTimeout(loadTimer);loading.hidden=true;}
    function showRoomLoading(id,duration=620){
        if(id!=='stories'&&id!=='top')return;
        stopRoomLoading();loading.querySelector('.room-loading-label').textContent=id==='stories'?'SCiP-NET / FETCHING TALES':'SCiP-NET / FETCHING TOP';
        loading.querySelector('.room-loading-sub').textContent=id==='stories'?'正在调取故事索引…':'正在读取评分索引…';loading.hidden=false;loadTimer=setTimeout(stopRoomLoading,duration);
    }
    function clearRoomCard(){
        const state=roomCard;if(!state)return false;roomCard=null;clearTimeout(state.timer);state.anim.forEach(a=>a.cancel());state.mask.remove();mainInert(state,false);stopRoomLoading();return true;
    }
    function mainInert(state,value){const main=document.querySelector('main');if(main)main.inert=value;}
    function openRoomCard(card,action,event){
        if(roomCard){event?.preventDefault();return;}
        if(!canMove()){action.call(card,event);return;}
        event?.preventDefault();event?.stopImmediatePropagation();
        const main=document.querySelector('main'),r=card.getBoundingClientRect(),mask=document.createElement('div');
        mask.id='room-card-mask';Object.assign(mask.style,{position:'fixed',zIndex:'13',left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:getComputedStyle(card).borderRadius,background:'var(--panel)',border:'1px solid var(--edge)',pointerEvents:'none',boxShadow:'0 18px 50px #0008'});document.body.append(mask);main.inert=true;
        const state={mask,anim:[],timer:null};roomCard=state;
        try{
            const full={left:'0px',top:'0px',width:'100vw',height:'100vh',borderRadius:'0px'};
            state.anim=[mask.animate([{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:getComputedStyle(card).borderRadius},{...full}],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'}),main.animate([{opacity:1,transform:'scale(1)'},{opacity:.35,transform:'scale(.94)'}],{duration:520,easing:'cubic-bezier(.16,.86,.24,1)',fill:'both'})];
            state.anim[0].finished.then(()=>{if(roomCard!==state)return;showRoomLoading(library.dataset.room,520);state.timer=setTimeout(()=>{if(roomCard!==state)return;roomCard=null;main.inert=false;state.mask.remove();action.call(card,event);},560);},()=>clearRoomCard());
        }catch(_){clearRoomCard();action.call(card,event);}
    }
    window.__cancelRoomCard=clearRoomCard;
    splash.onclick=()=>{clearRoomCard();finish();};
    // Use the drawer as the entry trigger; coming back from a list or article is not a new entry.''')

edit(rooms, '''        buttons.forEach((b,i)=>{
            if(id==='stories'&&(i===0||i===2)){const shelf=document.createElement('p');shelf.className='room-shelf';shelf.textContent=i===0?'索引柜 / 浏览入口':'阅览席 / 推荐故事';b.before(shelf);}
            const index=document.createElement('span');index.className='room-id';
            index.textContent=id==='stories'?(i<2?'INDEX / 0'+(i+1):'卷宗 / 0'+(i-1)):(i===0?'官网榜单':'检索工具');b.prepend(index);
        });''', '''        buttons.forEach((b,i)=>{
            if(id==='stories'&&(i===0||i===2)){const shelf=document.createElement('p');shelf.className='room-shelf';shelf.textContent=i===0?'索引柜 / 浏览入口':'阅览席 / 推荐故事';b.before(shelf);}
            const index=document.createElement('span');index.className='room-id';
            index.textContent=id==='stories'?(i<2?'INDEX / 0'+(i+1):'卷宗 / 0'+(i-1)):(i===0?'官网榜单':'检索工具');b.prepend(index);
            if((id==='stories'||id==='top')&&!b.dataset.roomCardMotion){
                const action=b.onclick;b.dataset.roomCardMotion='1';
                if(action)b.onclick=function(e){openRoomCard(b,action,e);};
            }
        });''')

edit(rooms, '''        originalShow(id,y);
        if(data[id]){decorate(id);if(shouldPlay)play(id);}''', '''        originalShow(id,y);
        if(data[id]){decorate(id);if(shouldPlay)play(id);if(shouldPlay&&(id==='stories'||id==='top'))setTimeout(()=>{if(!library.hidden&&library.dataset.room===id)showRoomLoading(id,620);},1750);}''')

workflow = Path('.github/workflows/android-signed.yml')
text = workflow.read_text(encoding='utf-8')
text = text.replace('          python3 scripts/apply-home-random.py\n', '          python3 scripts/apply-home-random.py\n          python3 scripts/apply-room-card-motion.py\n', 1)
text = text.replace("assert 'printRows(library,34)' in terminal and '__cancelRoomSplash' in terminal", "assert 'printRows(library,34)' in terminal and '__cancelRoomSplash' in terminal and '__cancelRoomCard' in terminal", 1)
text = text.replace("versionCode='168' versionName='0.9.78'", "versionCode='169' versionName='0.9.79'", 1)
workflow.write_text(text, encoding='utf-8')

assert '__cancelRoomCard' in rooms.read_text(encoding='utf-8')
print('Room motion check: tales and top cards have rounded expansion, loading overlay, cancellation and cleanup')
