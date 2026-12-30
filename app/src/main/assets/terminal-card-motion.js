;(() => {
  'use strict';
  const main=document.querySelector('main'), links=document.getElementById('links');
  if(!main||!links)return;
  const duration=520,easing='cubic-bezier(.16,.86,.24,1)';
  const normal={transform:'scale(1)',filter:'brightness(1)',opacity:1};
  const dim={transform:'scale(.94)',filter:'brightness(.22)',opacity:.35};
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const canMove=()=>document.body.classList.contains('motion')&&!reduced.matches&&!!main.animate;
  let active=null;
  const full=()=>({left:'0px',top:'0px',width:innerWidth+'px',height:innerHeight+'px',borderRadius:'0px'});
  function bounds(card){const r=card.getBoundingClientRect();return {left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:'8px'};}
  function clear(state){
    if(active!==state)return;
    active=null;clearTimeout(state.timer);state.anim.forEach(a=>a.cancel());state.mask.remove();
    main.inert=state.inert;main.style.transformOrigin=state.origin;
  }
  function play(state,view,frames){const a=view.animate(frames,{duration,easing,fill:'both'});state.anim.push(a);return a;}
  function open(card,route,delay){
    if(active)return;
    if(!canMove()){route();return;}
    const start=bounds(card), mask=document.createElement('div');
    mask.className='home-card-mask';mask.setAttribute('aria-hidden','true');
    mask.style.cssText='position:fixed;z-index:2147483646;box-sizing:border-box;background:var(--panel,#10231d);border:1px solid var(--edge,#34574a);box-shadow:0 12px 38px #0009;pointer-events:none';
    Object.assign(mask.style,start);document.body.append(mask);
    const state={card,mask,anim:[],phase:'opening',inert:main.inert,origin:main.style.transformOrigin};active=state;
    main.style.transformOrigin='50% '+(scrollY+innerHeight/2-main.offsetTop)+'px'; main.inert=true;
    try{
      play(state,mask,[start,full()]);play(state,main,[normal,dim]);
      state.timer=setTimeout(()=>{if(active!==state)return;state.phase='opened';try{route();}catch(_){clear(state);}},delay);
    }catch(_){clear(state);route();}
  }
  window.__homeCardLaunch=(id,route)=>{const card=document.getElementById(id);if(card)open(card,route,180);};
  window.__homeCardCancel=()=>{
    if(!active||active.phase==='opened')return false;
    clear(active);return true;
  };
  window.__homeCardReturn=()=>{
    const state=active;if(!state||state.phase==='returning')return;
    if(state.phase==='opening'||!canMove()||!state.card.isConnected||!state.card.getClientRects().length){clear(state);return;}
    state.phase='returning';clearTimeout(state.timer);
    state.anim.forEach(a=>a.cancel());state.anim=[];Object.assign(state.mask.style,full());
    try{
      const flight=play(state,state.mask,[full(),bounds(state.card)]);play(state,main,[dim,normal]);
      const end=()=>{if(active!==state)return;clear(state);state.card.focus({preventScroll:true});};
      flight.finished.then(end,end);state.timer=setTimeout(end,duration+160);
    }catch(_){clear(state);}
  };
  links.addEventListener('click',e=>{
    const card=e.target.closest('button[data-catalog-slug]');
    if(!card||!links.contains(card))return;
    e.stopImmediatePropagation();e.preventDefault();
    open(card,()=>openWiki(card.dataset.catalogSlug,card.textContent),duration);
  },true);
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&window.__homeCardCancel())e.preventDefault();});
  reduced.addEventListener?.('change',()=>{if(reduced.matches&&active&&active.phase!=='opened')clear(active);});
})();
