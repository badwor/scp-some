;(() => {
    'use strict';
    const library=document.getElementById('library'), list=document.getElementById('links');
    if(!library||!list||typeof show!=='function')return;
    const data={library:['ARCHIVES','项目档案 / CN-07'],stories:['TALES','故事档案室 / 阅览席 07'],top:['TOP RATED','评分索引 / 中文维基']};
    const style=document.createElement('style');
    style.textContent=`
#library[data-room=stories]{--shelf:#dec69a}
#library[data-room=stories] .room-intro{background:radial-gradient(ellipse at 82% 0%,#dbac5b28,transparent 72%),repeating-linear-gradient(0deg,transparent 0 5px,#c9ac7412 5px 6px),var(--panel);border:1px solid var(--edge);border-inline-start:3px solid #ab8856;padding:17px 18px;margin:0 0 22px}
.room-intro p{margin:5px 0 0;font-size:14px;color:var(--muted)}.room-mark{font:12px/1.6 monospace;letter-spacing:.12em;color:var(--ink)}
#library[data-room=stories] .room-mark,#library[data-room=stories] .room-id{color:var(--shelf)}
#library[data-room=stories] #links button{background:linear-gradient(90deg,#bc98551d,transparent 48%),var(--panel);border-inline-start:3px solid #977a4f;min-height:74px}
#library[data-room=top] .room-intro{border-block:1px solid var(--edge);padding:12px 0;margin-bottom:20px}
#library[data-room=top] #links button{border-radius:3px;background:none}#library[data-room=top] #links button:first-of-type{background:var(--panel);border-inline-start:3px solid var(--ink)}
.room-id{display:block;color:var(--ink);font:11px/1.4 monospace;letter-spacing:.13em;margin-bottom:5px}.room-shelf{margin:13px 0 0;color:var(--muted);font-size:12px;letter-spacing:.1em}
#room-splash{position:fixed;inset:0;z-index:12;background:var(--bg);display:grid;place-items:center;text-align:center;color:var(--ink);padding:16px}#room-splash[hidden]{display:none!important}#room-splash small{display:block;letter-spacing:.13em;margin:15px 0;color:var(--muted)}#room-word{display:inline-block;font:600 clamp(18px,6vw,44px)/1 monospace;letter-spacing:.18em;border-inline:2px solid currentColor;padding:0 .5em;white-space:nowrap}#room-skip{position:absolute;bottom:max(18px,env(safe-area-inset-bottom));right:6vw}
@media(prefers-reduced-motion:no-preference){body.motion #library[data-room=stories] .room-intro:not([hidden]){animation:shelf-light .55s ease-out}@keyframes shelf-light{from{opacity:.6}to{opacity:1}}}`;
    document.head.append(style);
    const intro=document.createElement('div'), mark=document.createElement('div'), caption=document.createElement('p');
    intro.className='room-intro';mark.className='room-mark';intro.append(mark,caption);document.getElementById('category').after(intro);
    function decorate(id){
        library.dataset.room=id;intro.hidden=id==='library';
        if(id==='stories'){mark.textContent='TALES / 故事阅览室';caption.textContent='台灯亮着。档案里没有收容等级，只有留下故事的人。';}
        if(id==='top'){mark.textContent='RATING INDEX / 评分索引';caption.textContent='在线榜单以中文维基的实际评分为准；本地演示评分另列。';}
        const buttons=[...list.querySelectorAll('button')];
        if(id==='library'||!buttons.length||list.querySelector('.room-id'))return;
        buttons.forEach((b,i)=>{
            if(id==='stories'&&(i===0||i===2)){const shelf=document.createElement('p');shelf.className='room-shelf';shelf.textContent=i===0?'索引柜 / 浏览入口':'阅览席 / 推荐故事';b.before(shelf);}
            const index=document.createElement('span');index.className='room-id';
            index.textContent=id==='stories'?(i<2?'INDEX / 0'+(i+1):'卷宗 / 0'+(i-1)):(i===0?'官网榜单':'检索工具');b.prepend(index);
        });
    }
    const splash=document.createElement('div');splash.id='room-splash';splash.hidden=true;splash.setAttribute('role','dialog');splash.setAttribute('aria-modal','true');splash.setAttribute('aria-label','栏目转场');
    const block=document.createElement('div'), above=document.createElement('small'), word=document.createElement('div'), below=document.createElement('small'), skip=document.createElement('button');
    above.textContent='── SCiP-NET / CN-07 ──';word.id='room-word';skip.type='button';skip.id='room-skip';skip.className='plain';skip.textContent='跳过 ›';block.append(above,word,below);splash.append(block,skip);document.body.append(splash);
    let finish=()=>{};
    function play(id){
        if(!document.body.classList.contains('motion')||matchMedia('(prefers-reduced-motion: reduce)').matches||!word.animate)return;
        const main=document.querySelector('main'),animations=[];let timer;const previous=document.activeElement;
        function end(){if(splash.hidden)return;splash.hidden=true;clearTimeout(timer);animations.forEach(a=>a.cancel());document.removeEventListener('keydown',key);main.inert=false;if(document.activeElement===document.body&&previous?.isConnected)previous.focus({preventScroll:true});}
        function key(e){if(e.key==='Escape'){e.preventDefault();end();}}
        finish=end;word.textContent=data[id][0];below.textContent=data[id][1];splash.hidden=false;main.inert=true;skip.focus({preventScroll:true});document.addEventListener('keydown',key);timer=setTimeout(end,1700);
        try{const timing={duration:1100,fill:'both'};const a=word.animate([{opacity:.56,transform:'scale(1.25)',filter:'blur(8px)',easing:'cubic-bezier(.28,.48,.32,1)'},{offset:.37,opacity:1,transform:'scale(1)',filter:'blur(0px)'},{offset:.66,opacity:1,transform:'scale(1)',filter:'blur(0px)',easing:'ease-in'},{opacity:0,transform:'scale(.62)',filter:'blur(10px)'}],timing);animations.push(a);for(const label of [above,below])animations.push(label.animate([{opacity:0},{offset:.27,opacity:1},{offset:.75,opacity:1},{opacity:0}],timing));a.onfinish=end;}catch(_){end();}
    }
    splash.onclick=()=>finish();
    // Use the drawer as the entry trigger; coming back from a list or article is not a new entry.
    let entry='';
    document.getElementById('drawer').addEventListener('click',e=>{const tile=e.target.closest('[data-page]');entry=tile&&data[tile.dataset.page]?tile.dataset.page:'';},true);
    const originalShow=show;
    show=function(id,y=0){
        finish();const shouldPlay=entry===id&&(library.hidden||library.dataset.room!==id);entry='';
        originalShow(id,y);
        if(data[id]){decorate(id);if(shouldPlay)play(id);}
    };
    new MutationObserver(()=>{const id=library.dataset.room;if(data[id]&&!library.hidden)decorate(id);}).observe(list,{childList:true});
})();
