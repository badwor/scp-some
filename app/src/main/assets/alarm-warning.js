;(() => {
  'use strict';
  const button=document.getElementById('alarm');
  if(!button||typeof dismiss!=='function'||typeof alarm!=='function')return;
  const style=document.createElement('style');
  style.textContent=`
    .alarm-live-lights{position:fixed;inset:0;z-index:4;overflow:hidden;pointer-events:none}
    .alarm-light-mask{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
    .alarm-live-light{position:absolute;top:var(--lamp-y);width:14px;height:22px;transform:translateY(-50%);border:1px solid #ffd4cc;border-radius:5px;background:#ffb0a3;box-shadow:0 0 8px #ff9b8e,0 0 23px #f54}
    .alarm-live-light[data-side=left]{left:5px}.alarm-live-light[data-side=right]{right:5px}
    .alarm-warning{position:fixed;inset:0;z-index:30;display:grid;place-items:center;overflow:hidden;touch-action:none;color:#ff998a}
    .alarm-warning__core{z-index:1;display:grid;justify-items:stretch;gap:12px;text-align:center;opacity:0;filter:blur(16px)}
    .alarm-warning__word{font:800 clamp(24px,15vw,138px)/1 monospace;letter-spacing:.055em;white-space:nowrap}
    .alarm-warning__band{height:clamp(7px,2vw,11px);background:repeating-linear-gradient(135deg,currentColor 0 12px,transparent 12px 22px);background-size:66px 100%;animation:warning-tape-x 3s linear infinite}
    .alarm-warning__band:last-child{animation-direction:reverse}
    .alarm-warning>.alarm-light-mask{z-index:2}
    .alarm-warning__skip{position:absolute;z-index:4;right:6vw;bottom:max(18px,env(safe-area-inset-bottom));width:auto;min-height:44px;color:inherit;background:#160b09;border-color:#66332f;text-align:center}
    @keyframes warning-tape-x{to{background-position:66px 0}}
  `;
  document.head.append(style);
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const lampRows=[.17,.50,.83], sides=['left','right'];
  let running=false,liveLayer=null,liveCanvas=null,liveContext=null;

  function makeMask(){const canvas=document.createElement('canvas');canvas.className='alarm-light-mask';canvas.setAttribute('aria-hidden','true');return canvas;}
  function lightMask(canvas,ctx,w,h,dark,light){
    if(!ctx||!w||!h)return;
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
    ctx.clearRect(0,0,w,h);
    ctx.fillStyle=`rgba(0,0,0,${dark})`;ctx.fillRect(0,0,w,h);
    if(!light)return;
    // Remove shade first so covered content retains its actual contrast.
    function pools(composite,stops){
      ctx.globalCompositeOperation=composite;ctx.globalAlpha=light;
      lampRows.forEach(y=>sides.forEach(side=>{
        ctx.save();ctx.translate(w*(side==='left'?.18:.82),h*y);
        ctx.scale(w*.36,Math.min(h*.19,w*.32));
        const glow=ctx.createRadialGradient(0,0,0,0,0,1);
        stops.forEach(([offset,color])=>glow.addColorStop(offset,color));
        ctx.fillStyle=glow;ctx.fillRect(-1,-1,2,2);ctx.restore();
      }));
    }
    pools('destination-out',[[0,'#000'],[.34,'#000e'],[.68,'#0007'],[1,'#0000']]);
    // A thin wash of red gives the revealed content a soft halo, without tinting the shadows.
    pools('source-over',[[0,'#ff897522'],[.4,'#ff55451b'],[.73,'#ff55450c'],[1,'#ff554500']]);
    ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';
  }
  function repaintLive(){if(liveLayer)lightMask(liveCanvas,liveContext,liveLayer.clientWidth,liveLayer.clientHeight,.60,1);}
  function setLiveLights(on){
    if(!on){window.removeEventListener('resize',repaintLive);liveLayer?.remove();liveLayer=liveCanvas=liveContext=null;return;}
    if(liveLayer)return;
    liveLayer=document.createElement('div');liveLayer.className='alarm-live-lights';liveLayer.setAttribute('aria-hidden','true');
    liveCanvas=makeMask();liveContext=liveCanvas.getContext('2d');liveLayer.append(liveCanvas);
    lampRows.forEach(y=>sides.forEach(side=>{
      const lamp=document.createElement('i');lamp.className='alarm-live-light';lamp.dataset.side=side;lamp.style.setProperty('--lamp-y',(y*100)+'%');liveLayer.append(lamp);
    }));
    document.body.append(liveLayer);window.addEventListener('resize',repaintLive);repaintLive();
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
    const shade=makeMask(),ctx=shade.getContext('2d');if(!ctx){done();return;}
    const skip=document.createElement('button');skip.className='plain alarm-warning__skip';skip.type='button';skip.textContent='跳过 ›';
    core.append(band(),word,band());layer.append(core,shade,skip);
    running=true;const main=document.querySelector('main'),wasInert=main.inert;main.inert=true;document.body.append(layer);skip.focus({preventScroll:true});
    let frame,timer,ended=false,lightsOn=false;
    function finish(){if(ended)return;ended=true;cancelAnimationFrame(frame);clearTimeout(timer);document.removeEventListener('keydown',key);layer.remove();main.inert=wasInert;running=false;done();}
    function key(e){if(e.key==='Escape'){e.preventDefault();finish();}}
    document.addEventListener('keydown',key);skip.onclick=finish;
    const start=performance.now();
    function ease(t,a,b){const p=Math.max(0,Math.min(1,(t-a)/(b-a)));return p*p*(3-2*p);}
    function paint(now){
      if(ended)return;const t=now-start;if(t>=3650||reduced.matches){finish();return;}
      if(t>=1320&&!lightsOn){lightsOn=true;setLiveLights(true);}
      const clarity=ease(t,470,1210),fade=1-ease(t,2760,3650);
      lightMask(shade,ctx,layer.clientWidth,layer.clientHeight,(lightsOn?.20:.64)*ease(t,0,510),lightsOn?1:0);
      core.style.opacity=String(clarity);core.style.filter=`blur(${16*(1-clarity)}px)`;layer.style.opacity=String(fade);frame=requestAnimationFrame(paint);
    }
    timer=setTimeout(finish,3800);frame=requestAnimationFrame(paint);
  }
  button.onclick=()=>dismiss(()=>{
    const on=!document.body.classList.contains('alert');
    const activate=()=>{alarm(on);if(on&&!document.body.classList.contains('front')){show('home');reach();}record(on?'启动警报演练':'解除警报');window.scrollTo(0,0);};
    if(on)warning(activate);else activate();
  });
})();
