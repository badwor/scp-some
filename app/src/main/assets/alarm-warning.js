;(() => {
  'use strict';
  const button=document.getElementById('alarm');
  if(!button||typeof dismiss!=='function'||typeof alarm!=='function')return;
  const style=document.createElement('style');
  style.textContent=`
  .alarm-warning{position:fixed;inset:0;z-index:30;display:grid;place-items:center;overflow:hidden;background:rgba(0,0,0,.96);color:#ff998a;isolation:isolate}
  .alarm-warning__field{position:absolute;inset:0;background:radial-gradient(ellipse at center,#24100e 0%,#090707 62%,#000 100%)}
  .alarm-warning__core{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:clamp(13px,2.5vh,24px);text-align:center;padding:24px;width:min(92vw,720px)}
  .alarm-warning__band{position:relative;width:min(56vw,320px);height:5px;flex:none;background:repeating-linear-gradient(90deg,#ff998a 0 18px,transparent 18px 30px);background-size:120px 5px;filter:drop-shadow(0 0 7px #ff998a80);animation:warning-tape-x .72s linear infinite}
  .alarm-warning__word{font:800 clamp(54px,18vw,148px)/.95 system-ui,sans-serif;letter-spacing:.08em;color:#ff998a;opacity:.2;filter:blur(16px);text-shadow:0 0 32px #ff998a90,0 0 70px #ff332a50}
  .alarm-warning__caption{margin-top:0;color:#ff998a;font:12px/1.6 monospace;letter-spacing:.16em;opacity:0}
  .alarm-warning__skip{position:absolute;z-index:2;right:max(18px,6vw);bottom:18px;width:auto;min-height:42px;border:1px solid #80534b;background:#100b0a;color:#ff998a;padding:8px 14px;font:12px monospace;letter-spacing:.08em}
  @keyframes warning-tape-x{from{background-position-x:0}to{background-position-x:120px}}
  @media(prefers-reduced-motion:reduce){.alarm-warning__band{animation:none}}
  `;
  document.head.appendChild(style);
  let running=null;
  function warning(done){
    if(!document.body.classList.contains('motion')||matchMedia('(prefers-reduced-motion: reduce)').matches||!Element.prototype.animate){done();return;}
    running?.finish();
    const layer=document.createElement('div');layer.className='alarm-warning';layer.setAttribute('role','alertdialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','模拟警报演练预警');
    const field=document.createElement('div');field.className='alarm-warning__field';
    const core=document.createElement('div');core.className='alarm-warning__core';
    const top=document.createElement('div');top.className='alarm-warning__band';
    const word=document.createElement('div');word.className='alarm-warning__word';word.textContent='WARNING';
    const bottom=document.createElement('div');bottom.className='alarm-warning__band';
    const caption=document.createElement('div');caption.className='alarm-warning__caption';caption.textContent='模拟警报演练 / 收容警戒即将启动';
    const skip=document.createElement('button');skip.type='button';skip.className='alarm-warning__skip';skip.textContent='立即进入演练 ›';
    core.append(top,word,bottom,caption);layer.append(field,core,skip);document.body.appendChild(layer);
    let ended=false;const animations=[];let timer;
    const finish=()=>{if(ended)return;ended=true;clearTimeout(timer);animations.forEach(a=>a.cancel());layer.remove();if(running?.layer===layer)running=null;done();};
    running={layer,finish};skip.addEventListener('click',finish);layer.addEventListener('click',e=>{if(e.target===layer)finish();});timer=setTimeout(finish,1550);
    animations.push(word.animate([
      {opacity:.16,filter:'blur(18px)',offset:0,easing:'cubic-bezier(.2,.75,.25,1)'},
      {opacity:1,filter:'blur(0px)',offset:.42},
      {opacity:.12,filter:'blur(16px)',offset:1}
    ],{duration:1350,fill:'both'}));
    animations.push(caption.animate([{opacity:0},{opacity:1,offset:.36},{opacity:0}],{duration:1300,fill:'both'}));
    animations.push(field.animate([{opacity:.45},{opacity:1,offset:.35},{opacity:.35}],{duration:1450,fill:'both'}));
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
