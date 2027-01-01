;(() => {
  'use strict';
  const button=document.getElementById('alarm');
  if(window.__scipLiveLights)return;
  const style=document.createElement('style');
  style.textContent=`
    .alarm-live-lights{position:fixed;inset:0;z-index:80;overflow:hidden;pointer-events:none}
    .alarm-light-mask{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
    .alarm-warning{position:fixed;inset:0;z-index:81;display:grid;place-items:center;overflow:hidden;touch-action:none;color:#ff998a}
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
  const lampRows=[.17,.50,.83],sides=['left','right'];
  let running=false,liveLayer=null,liveCanvas=null,liveContext=null;
  function makeMask(){const c=document.createElement('canvas');c.className='alarm-light-mask';c.setAttribute('aria-hidden','true');return c;}
  const steady = [1, 1];
  const ease = (t,a,b) => {const p=Math.max(0,Math.min(1,(t-a)/(b-a)));return p*p*(3-2*p);};
  const rising = t => [ease(t,0,1250),ease(t,280,1530)];
  let liveFrame=0,liveStart=0;
  function coneMask(canvas,ctx,w,h,dark,levels){
    if(!ctx||!w||!h)return;
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
    ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;
    ctx.clearRect(0,0,w,h);ctx.fillStyle=`rgba(0,0,0,${dark})`;ctx.fillRect(0,0,w,h);
    const length=w*.84, half=Math.min(h*.17,w*.30);
    // Inward axes stay nearly horizontal; each row has its own small tilt.
    const tilts=[[-5,2,5.5],[4,-2.5,-6]];
    for(const mode of ['destination-out','source-over']){
      ctx.globalCompositeOperation=mode;
      for(const [i,side] of sides.entries()){
        if(levels[i]<=0)continue;
        const left=side==='left';
        for(const [j,row] of lampRows.entries()){
          ctx.save();ctx.translate(w*(left?-.16:1.16),h*(row+(left?-.055:.055)));ctx.scale(left?1:-1,1);
          ctx.rotate(tilts[i][j]*Math.PI/180);
          const cut=mode==='destination-out';
          const g=ctx.createLinearGradient(0,0,length,0);
          g.addColorStop(0,cut?'rgba(0,0,0,1)':'rgba(255,123,105,.19)');
          g.addColorStop(.48,cut?'rgba(0,0,0,.88)':'rgba(255,98,82,.12)');
          g.addColorStop(.83,cut?'rgba(0,0,0,.27)':'rgba(255,87,70,.035)');
          g.addColorStop(1,cut?'rgba(0,0,0,0)':'rgba(255,75,60,0)');
          ctx.fillStyle=g;
          // Give the widest layers the least weight for a soft, feathered edge.
          const steps=16;
          for(let k=0;k<steps;k++){
            const f=(k+.5)/steps, edge=half*(1-f*.72);
            const weight=(6*f*(1-f))/steps;
            ctx.globalAlpha=levels[i]*(cut?1-Math.pow(.04,weight):1.25*weight);
            ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(length,-edge);ctx.lineTo(length,edge);ctx.closePath();ctx.fill();
          }
          ctx.restore();
        }
      }
    }
    ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';
  }
  function repaint(now=performance.now()){
    if(!liveLayer)return;
    const elapsed=now-liveStart;
    const moving=liveStart>0&&elapsed<1530&&!reduced.matches&&document.body.classList.contains('motion');
    coneMask(liveCanvas,liveContext,liveLayer.clientWidth,liveLayer.clientHeight,.60,moving?rising(elapsed):steady);
    return moving;
  }
  function tickLive(now){liveFrame=repaint(now)?requestAnimationFrame(tickLive):0;}
  function resizeLive(){repaint();}
  function setLiveLights(on,gradual=false){
    if(!on){window.removeEventListener('resize',resizeLive);cancelAnimationFrame(liveFrame);liveFrame=0;liveLayer?.remove();liveLayer=liveCanvas=liveContext=null;return;}
    if(liveLayer)return;
    liveLayer=document.createElement('div');liveLayer.className='alarm-live-lights';liveLayer.setAttribute('aria-hidden','true');
    liveCanvas=makeMask();liveContext=liveCanvas.getContext('2d');liveLayer.append(liveCanvas);document.body.append(liveLayer);window.addEventListener('resize',resizeLive);liveStart=gradual?performance.now():0;tickLive(performance.now());
  }
  window.__scipLiveLights=(on)=>setLiveLights(!!on);
  if(!button||typeof dismiss!=='function'||typeof alarm!=='function')return;
  const originalAlarm=alarm;alarm=function(on){originalAlarm(on);setLiveLights(!!on,!running);window.ScipOnline?.syncEffects?.();};
  function warning(done){
    if(running)return;
    if(reduced.matches||!document.body.classList.contains('motion')){done();return;}
    const layer=document.createElement('div');layer.className='alarm-warning';layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','警报演练预警');
    const core=document.createElement('div');core.className='alarm-warning__core';const word=document.createElement('div');word.className='alarm-warning__word';word.textContent='WARNING';
    const band=()=>{const x=document.createElement('div');x.className='alarm-warning__band';x.setAttribute('aria-hidden','true');return x;};
    const shade=makeMask(),ctx=shade.getContext('2d');if(!ctx){done();return;}
    const skip=document.createElement('button');skip.className='plain alarm-warning__skip';skip.type='button';skip.textContent='跳过 ›';core.append(band(),word,band());layer.append(core,shade,skip);
    running=true;const main=document.querySelector('main'),wasInert=main.inert;main.inert=true;document.body.append(layer);skip.focus({preventScroll:true});
    let frame,timer,ended=false;
    function finish(){if(ended)return;ended=true;cancelAnimationFrame(frame);clearTimeout(timer);document.removeEventListener('keydown',key);layer.remove();main.inert=wasInert;setLiveLights(true);running=false;done();}
    function key(e){if(e.key==='Escape'){e.preventDefault();finish();}}
    document.addEventListener('keydown',key);skip.onclick=finish;
    const start=performance.now();function ease(t,a,b){const p=Math.max(0,Math.min(1,(t-a)/(b-a)));return p*p*(3-2*p);}
    function paint(now){
      if(ended)return;const t=now-start;if(t>=3650||reduced.matches){finish();return;}
      const clarity=ease(t,470,1210),fade=1-ease(t,2760,3650);
      coneMask(shade,ctx,layer.clientWidth,layer.clientHeight,.60*ease(t,0,510),rising(t-1240));
      core.style.opacity=String(clarity*fade);core.style.filter=`blur(${16*(1-clarity)}px)`;skip.style.opacity=String(fade);frame=requestAnimationFrame(paint);
    }
    timer=setTimeout(finish,3800);frame=requestAnimationFrame(paint);
  }
  button.onclick=()=>dismiss(()=>{const on=!document.body.classList.contains('alert');const activate=()=>{alarm(on);if(on&&!document.body.classList.contains('front')){show('home');reach();}record(on?'启动警报演练':'解除警报');window.scrollTo(0,0);};if(on)warning(activate);else activate();});
})();
