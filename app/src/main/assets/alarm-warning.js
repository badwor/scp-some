;(() => {
  'use strict';
  const button=document.getElementById('alarm');
  if(!button||typeof dismiss!=='function'||typeof alarm!=='function')return;
  const style=document.createElement('style');
  style.textContent=`
    .alarm-warning{position:fixed;inset:0;z-index:30;display:grid;place-items:center;overflow:hidden;touch-action:none;color:#ff998a}
    .alarm-warning__core{z-index:1;display:grid;justify-items:stretch;gap:12px;text-align:center;opacity:0;filter:blur(16px)}
    .alarm-warning__word{font:800 clamp(24px,15vw,138px)/1 monospace;letter-spacing:.055em;white-space:nowrap}
    .alarm-warning__band{height:clamp(7px,2vw,11px);background:repeating-linear-gradient(135deg,currentColor 0 12px,transparent 12px 22px);background-size:66px 100%;animation:warning-tape-x 3s linear infinite}
    .alarm-warning__band:last-child{animation-direction:reverse}
    .alarm-warning__shade{position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none}
    .alarm-warning__lamp{position:absolute;z-index:3;left:94%;top:30%;width:12px;height:18px;transform:translate(-50%,-50%);border:1px solid #ffc6bb;border-radius:4px;background:#ffada0;box-shadow:0 0 9px #ff9b8e,0 0 23px #f54;opacity:0;pointer-events:none}
    .alarm-warning__lamp--second{top:69%}
    .alarm-warning__skip{position:absolute;z-index:4;right:6vw;bottom:max(18px,env(safe-area-inset-bottom));width:auto;min-height:44px;color:inherit;background:#160b09;border-color:#66332f;text-align:center}
    @keyframes warning-tape-x{to{background-position:66px 0}}
  `;
  document.head.append(style);
  let running=false;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  function warning(done){
    if(running)return;
    if(reduced.matches||!document.body.classList.contains('motion')){done();return;}
    const layer=document.createElement('div');layer.className='alarm-warning';layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','模拟警报演练预警');
    const core=document.createElement('div');core.className='alarm-warning__core';
    const word=document.createElement('div');word.className='alarm-warning__word';word.textContent='WARNING';
    const band=()=>{const el=document.createElement('div');el.className='alarm-warning__band';el.setAttribute('aria-hidden','true');return el;};
    const lamp=second=>{const el=document.createElement('div');el.className='alarm-warning__lamp'+(second?' alarm-warning__lamp--second':'');el.setAttribute('aria-hidden','true');return el;};
    const shade=document.createElement('canvas');shade.className='alarm-warning__shade';shade.setAttribute('aria-hidden','true');
    const ctx=shade.getContext('2d');if(!ctx){done();return;}
    const lamps=[lamp(false),lamp(true)];
    const skip=document.createElement('button');skip.className='plain alarm-warning__skip';skip.type='button';skip.textContent='跳过 ›';
    core.append(band(),word,band());layer.append(core,shade,...lamps,skip);
    running=true;
    const main=document.querySelector('main'), wasInert=main.inert;
    main.inert=true;document.body.append(layer);skip.focus({preventScroll:true});
    let frame,timer,ended=false;
    function finish(){if(ended)return;ended=true;cancelAnimationFrame(frame);clearTimeout(timer);document.removeEventListener('keydown',key);layer.remove();main.inert=wasInert;running=false;done();}
    function key(e){if(e.key==='Escape'){e.preventDefault();finish();}}
    document.addEventListener('keydown',key);skip.onclick=finish;
    const start=performance.now();
    function ease(t,a,b){const p=Math.max(0,Math.min(1,(t-a)/(b-a)));return p*p*(3-2*p);}
    function paint(now){
      if(ended)return;
      const t=now-start;if(t>=3650||reduced.matches){finish();return;}
      const w=layer.clientWidth,h=layer.clientHeight;
      if(w&&h){
        if(shade.width!==w||shade.height!==h){shade.width=w;shade.height=h;}
        ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;ctx.clearRect(0,0,w,h);
        ctx.fillStyle=`rgba(0,0,0,${.64*ease(t,0,510)})`;ctx.fillRect(0,0,w,h);
        const strengths=[ease(t,1320,1540),ease(t,1690,1910)];
        strengths.forEach((strength,i)=>{
          lamps[i].style.opacity=String(strength);if(!strength)return;
          const sy=h*(i?.69:.30),sx=w*.94;
          const cx=w*.59,cy=h*(i?.58:.42);
          ctx.save();ctx.translate(cx,cy);ctx.rotate(Math.atan2(sy-cy,sx-cx));ctx.scale(w*.42,Math.min(w*.24,h*.18));
          const hole=ctx.createRadialGradient(0,0,0,0,0,1);hole.addColorStop(0,'rgba(0,0,0,1)');hole.addColorStop(.42,'rgba(0,0,0,.93)');hole.addColorStop(1,'rgba(0,0,0,0)');
          ctx.globalCompositeOperation='destination-out';ctx.globalAlpha=strength;ctx.fillStyle=hole;ctx.fillRect(-1,-1,2,2);ctx.restore();
        });
      }
      const clarity=ease(t,470,1210);core.style.opacity=String(clarity);core.style.filter=`blur(${16*(1-clarity)}px)`;
      layer.style.opacity=String(1-ease(t,2760,3650));
      frame=requestAnimationFrame(paint);
    }
    timer=setTimeout(finish,3800);frame=requestAnimationFrame(paint);
  }
  button.onclick=()=>dismiss(()=>{
    const on=!document.body.classList.contains('alert');
    const activate=()=>{
      alarm(on);
      if(on&&!document.body.classList.contains('front')){show('home');reach();}
      record(on?'启动警报演练':'解除警报');window.scrollTo(0,0);
    };
    if(on)warning(activate);else activate();
  });
})();
