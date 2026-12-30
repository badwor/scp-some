;(() => {
  'use strict';
  const button=document.getElementById('alarm');
  if(!button||typeof dismiss!=='function'||typeof alarm!=='function')return;
  const style=document.createElement('style');
  style.textContent=`
  .alarm-warning{position:fixed;inset:0;z-index:30;display:grid;place-items:center;overflow:hidden;background:rgba(0,0,0,.82);color:#ff998a;isolation:isolate}
  .alarm-warning__shade{position:absolute;inset:0;background:rgba(0,0,0,.58);opacity:0;pointer-events:none}
  .alarm-warning__core{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:clamp(13px,2.5vh,24px);text-align:center;padding:24px;width:min(92vw,900px)}
  .alarm-warning__band{position:relative;width:min(86vw,780px);height:9px;flex:none;background:repeating-linear-gradient(90deg,#ff998a 0 28px,transparent 28px 46px);background-size:184px 9px;filter:drop-shadow(0 0 8px #ff998a90);animation:warning-tape-x 1.8s linear infinite}
  .alarm-warning__word{font:800 clamp(54px,18vw,148px)/.95 system-ui,sans-serif;letter-spacing:.08em;color:#ff998a;opacity:.16;filter:blur(18px);text-shadow:0 0 32px #ff998a90,0 0 70px #ff332a50;white-space:nowrap}
  .alarm-warning__caption{margin-top:0;color:#ff998a;font:12px/1.6 monospace;letter-spacing:.16em;opacity:0}
  .alarm-warning__lamp{position:absolute;z-index:2;right:10vw;top:20%;width:18px;height:18px;border-radius:50%;background:#ff786c;box-shadow:0 0 8px #ff786c,0 0 24px #ff332a;opacity:0}
  .alarm-warning__lamp--second{top:72%;}
  .alarm-warning__lamp::after{content:'';position:absolute;right:4px;top:50%;width:72vw;height:120px;transform:translateY(-50%);transform-origin:right center;background:linear-gradient(90deg,transparent,#ff736622 70%,#ffb0a655);clip-path:polygon(100% 42%,0 0,0 100%,100% 58%);pointer-events:none}
  .alarm-warning__skip{position:absolute;z-index:3;right:max(18px,6vw);bottom:18px;width:auto;min-height:42px;border:1px solid #80534b;background:#100b0a;color:#ff998a;padding:8px 14px;font:12px monospace;letter-spacing:.08em}
  @keyframes warning-tape-x{from{background-position-x:0}to{background-position-x:184px}}
  @media(prefers-reduced-motion:reduce){.alarm-warning__band{animation:none}}
  `;
  document.head.appendChild(style);
  let running=null;
  function warning(done){
    if(!document.body.classList.contains('motion')||matchMedia('(prefers-reduced-motion: reduce)').matches||!Element.prototype.animate){done();return;}
    running?.finish();
    const layer=document.createElement('div');layer.className='alarm-warning';layer.setAttribute('role','alertdialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','模拟警报演练预警');
    const shade=document.createElement('div');shade.className='alarm-warning__shade';
    const core=document.createElement('div');core.className='alarm-warning__core';
    const top=document.createElement('div');top.className='alarm-warning__band';
    const word=document.createElement('div');word.className='alarm-warning__word';word.textContent='WARNING';
    const bottom=document.createElement('div');bottom.className='alarm-warning__band';
    const caption=document.createElement('div');caption.className='alarm-warning__caption';caption.textContent='模拟警报演练 / 收容警戒即将启动';
    const lamp1=document.createElement('div');lamp1.className='alarm-warning__lamp';
    const lamp2=document.createElement('div');lamp2.className='alarm-warning__lamp alarm-warning__lamp--second';
    const skip=document.createElement('button');skip.type='button';skip.className='alarm-warning__skip';skip.textContent='立即进入演练 ›';
    core.append(top,word,bottom,caption);layer.append(shade,core,lamp1,lamp2,skip);document.body.appendChild(layer);
    let ended=false;const animations=[];let timer;
    const finish=()=>{if(ended)return;ended=true;clearTimeout(timer);animations.forEach(a=>a.cancel());layer.remove();if(running?.layer===layer)running=null;done();};
    running={layer,finish};skip.addEventListener('click',finish);layer.addEventListener('click',e=>{if(e.target===layer)finish();});timer=setTimeout(finish,3000);
    animations.push(shade.animate([{opacity:0},{opacity:1,offset:.18},{opacity:1,offset:.82},{opacity:0}],{duration:2800,fill:'both'}));
    animations.push(word.animate([
      {opacity:.12,filter:'blur(22px)',offset:0},
      {opacity:1,filter:'blur(0px)',offset:.38},
      {opacity:1,filter:'blur(0px)',offset:.78},
      {opacity:0,filter:'blur(12px)',offset:1}
    ],{duration:2750,fill:'both',easing:'ease-in-out'}));
    animations.push(caption.animate([{opacity:0},{opacity:1,offset:.32},{opacity:1,offset:.78},{opacity:0}],{duration:2700,fill:'both'}));
    animations.push(lamp1.animate([{opacity:0,transform:'scale(.45)'},{opacity:1,transform:'scale(1)',offset:.34},{opacity:1,transform:'scale(1)',offset:.82},{opacity:0}],{duration:2600,fill:'both',delay:600,easing:'ease-in-out'}));
    animations.push(lamp2.animate([{opacity:0,transform:'scale(.45)'},{opacity:1,transform:'scale(1)',offset:.42},{opacity:1,transform:'scale(1)',offset:.84},{opacity:0}],{duration:2500,fill:'both',delay:820,easing:'ease-in-out'}));
  }
  button.onclick=()=>dismiss(()=>{
    const on=!document.body.classList.contains('alert');
    const activate=()=>{
      alarm(on);
      if(on&&!document.body.classList.contains('front')){show('home');reach();}
      record(on?'启动警报演练':'解除警报');
      window.scrollTo(0,0);
    };
    if(on)warning(activate);else activate();
  });
})();
