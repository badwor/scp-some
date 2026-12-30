;(() => {
  'use strict';
  const button=document.getElementById('alarm');
  if(!button||typeof dismiss!=='function'||typeof alarm!=='function')return;
  const style=document.createElement('style');
  style.textContent=`
    .alarm-live-lights{position:fixed;inset:0;z-index:4;overflow:hidden;pointer-events:none;mix-blend-mode:screen}
    .alarm-live-light{position:absolute;top:var(--lamp-y);width:14px;height:22px;transform:translateY(-50%);border:1px solid #ffc6bb;border-radius:5px;background:#ffada0;box-shadow:0 0 8px #ff9b8e,0 0 22px #f54;animation:alarm-lamp-pulse 1.25s ease-in-out infinite alternate;animation-delay:var(--lamp-delay)}
    .alarm-live-light[data-side=left]{left:5px}.alarm-live-light[data-side=right]{right:5px}
    .alarm-live-light::after{content:'';position:absolute;top:50%;width:min(46vw,580px);height:clamp(150px,29vh,300px);transform:translateY(-50%);opacity:.58;background:radial-gradient(ellipse at center,rgba(255,115,100,.21),rgba(255,70,58,.10) 42%,transparent 76%);filter:blur(9px)}
    .alarm-live-light[data-side=left]::after{left:0;clip-path:polygon(0 35%,100% 0,100% 100%,0 65%)}
    .alarm-live-light[data-side=right]::after{right:0;clip-path:polygon(100% 35%,0 0,0 100%,100% 65%)}
    @keyframes alarm-lamp-pulse{from{opacity:.48;filter:brightness(.78)}to{opacity:1;filter:brightness(1.45)}}
    .alarm-warning{position:fixed;inset:0;z-index:30;display:grid;place-items:center;overflow:hidden;touch-action:none;color:#ff998a}
    .alarm-warning__core{z-index:1;display:grid;justify-items:stretch;gap:12px;text-align:center;opacity:0;filter:blur(16px)}
    .alarm-warning__word{font:800 clamp(24px,15vw,138px)/1 monospace;letter-spacing:.055em;white-space:nowrap}
    .alarm-warning__band{height:clamp(7px,2vw,11px);background:repeating-linear-gradient(135deg,currentColor 0 12px,transparent 12px 22px);background-size:66px 100%;animation:warning-tape-x 3s linear infinite}
    .alarm-warning__band:last-child{animation-direction:reverse}
    .alarm-warning__shade{position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none}
    .alarm-warning__skip{position:absolute;z-index:4;right:6vw;bottom:max(18px,env(safe-area-inset-bottom));width:auto;min-height:44px;color:inherit;background:#160b09;border-color:#66332f;text-align:center}
    @keyframes warning-tape-x{to{background-position:66px 0}}
  `;
  document.head.append(style);
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let running=false,liveLayer=null;
  function setLiveLights(on){
    if(!on){liveLayer?.remove();liveLayer=null;return;}
    if(liveLayer?.isConnected)return;
    liveLayer=document.createElement('div');liveLayer.className='alarm-live-lights';liveLayer.setAttribute('aria-hidden','true');
    [.17,.335,.5,.665,.83].slice(1,4).forEach((y,row)=>['left','right'].forEach(side=>{
      const lamp=document.createElement('i');lamp.className='alarm-live-light';lamp.dataset.side=side;lamp.style.setProperty('--lamp-y',(y*100)+'%');lamp.style.setProperty('--lamp-delay',((row+(side==='right'?.5:0))*.17)+'s');liveLayer.append(lamp);
    }));
    document.body.append(liveLayer);
  }
  const originalAlarm=alarm;
  alarm=function(on){originalAlarm(on);setLiveLights(!!on);};
  function warning(done){
    if(running)return;
    if(reduced.matches||!document.body.classList.contains('motion')){done();return;}
    const layer=document.createElement('div');layer.className='alarm-warning';layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','模拟警报演练预警');
    const core=document.createElement('div');core.className='alarm-warning__core';
    const word=document.createElement('div');word.className='alarm-warning__word';word.textContent='WARNING';
    const band=()=>{const el=document.createElement('div');el.className='alarm-warning__band';el.setAttribute('aria-hidden','true');return el;};
    const shade=document.createElement('canvas');shade.className='alarm-warning__shade';shade.setAttribute('aria-hidden','true');const ctx=shade.getContext('2d');if(!ctx){done();return;}
    const skip=document.createElement('button');skip.className='plain alarm-warning__skip';skip.type='button';skip.textContent='跳过 ›';
    core.append(band(),word,band());layer.append(core,shade,skip);
    running=true;const main=document.querySelector('main'),wasInert=main.inert;main.inert=true;document.body.append(layer);skip.focus({preventScroll:true});
    let frame,timer,ended=false;
    function finish(){if(ended)return;ended=true;cancelAnimationFrame(frame);clearTimeout(timer);document.removeEventListener('keydown',key);layer.remove();main.inert=wasInert;running=false;done();}
    function key(e){if(e.key==='Escape'){e.preventDefault();finish();}}
    document.addEventListener('keydown',key);skip.onclick=finish;
    const start=performance.now();
    function ease(t,a,b){const p=Math.max(0,Math.min(1,(t-a)/(b-a)));return p*p*(3-2*p);}
    function paint(now){
      if(ended)return;const t=now-start;if(t>=3650||reduced.matches){finish();return;}
      const w=layer.clientWidth,h=layer.clientHeight;
      if(w&&h){
        if(shade.width!==w||shade.height!==h){shade.width=w;shade.height=h;}
        ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;ctx.clearRect(0,0,w,h);ctx.fillStyle=`rgba(0,0,0,${.64*ease(t,0,510)})`;ctx.fillRect(0,0,w,h);
        const strength=ease(t,1320,1540);
        if(strength){[.17,.335,.5,.665,.83].slice(1,4).forEach((y,row)=>['left','right'].forEach(side=>{
          const sx=side==='left'?w*.035:w*.965,sy=h*y,cx=w*.5,cy=sy+(row-1)*h*.07;
          ctx.save();ctx.translate(cx,cy);ctx.rotate(Math.atan2(sy-cy,sx-cx));ctx.scale(w*.47,Math.min(w*.23,h*.16));
          const hole=ctx.createRadialGradient(0,0,0,0,0,1);hole.addColorStop(0,'rgba(0,0,0,1)');hole.addColorStop(.42,'rgba(0,0,0,.93)');hole.addColorStop(1,'rgba(0,0,0,0)');
          ctx.globalCompositeOperation='destination-out';ctx.globalAlpha=strength;ctx.fillStyle=hole;ctx.fillRect(-1,-1,2,2);ctx.restore();
        }));}
      }
      const clarity=ease(t,470,1210);core.style.opacity=String(clarity);core.style.filter=`blur(${16*(1-clarity)}px)`;layer.style.opacity=String(1-ease(t,2760,3650));frame=requestAnimationFrame(paint);
    }
    timer=setTimeout(finish,3800);frame=requestAnimationFrame(paint);
  }
  button.onclick=()=>dismiss(()=>{
    const on=!document.body.classList.contains('alert');
    const activate=()=>{alarm(on);if(on&&!document.body.classList.contains('front')){show('home');reach();}record(on?'启动警报演练':'解除警报');window.scrollTo(0,0);};
    if(on){setLiveLights(true);warning(activate);}else activate();
  });
})();
