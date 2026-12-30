;(() => {
  'use strict';
  const button=document.getElementById('alarm');
  if(!button||typeof dismiss!=='function'||typeof alarm!=='function')return;
  const style=document.createElement('style');
  style.textContent=`
  .alarm-warning{position:fixed;inset:0;z-index:30;display:grid;place-items:center;overflow:hidden;background:rgba(0,0,0,.96);color:#f4f1e9;isolation:isolate}
  .alarm-warning__field{position:absolute;inset:0;background:radial-gradient(ellipse at center,#24100e 0%,#090707 62%,#000 100%)}
  .alarm-warning__band{position:absolute;left:-10%;width:120%;height:clamp(38px,8vh,72px);background:repeating-linear-gradient(135deg,#f3c629 0 22px,#111 22px 44px);background-size:100% 88px;box-shadow:0 0 24px #ffba1b35;animation:warning-tape 1.1s linear infinite}
  .alarm-warning__band--top{top:0}.alarm-warning__band--bottom{bottom:0;animation-direction:reverse}
  .alarm-warning__core{position:relative;z-index:1;text-align:center;padding:24px;width:min(92vw,720px)}
  .alarm-warning__word{font:800 clamp(54px,18vw,148px)/.95 system-ui,sans-serif;letter-spacing:.08em;color:#fff;transform:scale(1.28);opacity:.25;filter:blur(16px);text-shadow:0 0 32px #f33,0 0 70px #f20}
  .alarm-warning__caption{margin-top:20px;color:#f0c5bd;font:12px/1.6 monospace;letter-spacing:.16em;opacity:0}
  .alarm-warning__skip{position:absolute;z-index:2;right:max(18px,6vw);bottom:calc(clamp(38px,8vh,72px) + 12px);width:auto;min-height:42px;border:1px solid #80534b;background:#100b0a;color:#f0c5bd;padding:8px 14px;font:12px monospace;letter-spacing:.08em}
  @keyframes warning-tape{from{background-position:0 0}to{background-position:0 88px}}
  @media(prefers-reduced-motion:reduce){.alarm-warning__band{animation:none}}
  `;
  document.head.appendChild(style);
  let running=null;
  function warning(done){
    if(!document.body.classList.contains('motion')||matchMedia('(prefers-reduced-motion: reduce)').matches||!Element.prototype.animate){done();return;}
    running?.finish();
    const layer=document.createElement('div');layer.className='alarm-warning';layer.setAttribute('role','alertdialog');layer.setAttribute('aria-modal','true');layer.setAttribute('aria-label','模拟警报演练预警');
    const field=document.createElement('div');field.className='alarm-warning__field';
    const top=document.createElement('div');top.className='alarm-warning__band alarm-warning__band--top';
    const bottom=document.createElement('div');bottom.className='alarm-warning__band alarm-warning__band--bottom';
    const core=document.createElement('div');core.className='alarm-warning__core';
    const word=document.createElement('div');word.className='alarm-warning__word';word.textContent='WARNING';
    const caption=document.createElement('div');caption.className='alarm-warning__caption';caption.textContent='模拟警报演练 / 收容警戒即将启动';
    const skip=document.createElement('button');skip.type='button';skip.className='alarm-warning__skip';skip.textContent='立即进入演练 ›';
    core.append(word,caption);layer.append(field,top,bottom,core,skip);document.body.appendChild(layer);
    let ended=false;const animations=[];let timer;
    const finish=()=>{if(ended)return;ended=true;clearTimeout(timer);animations.forEach(a=>a.cancel());layer.remove();if(running?.layer===layer)running=null;done();};
    running={layer,finish};skip.addEventListener('click',finish);
    layer.addEventListener('click',e=>{if(e.target===layer)finish();});
    timer=setTimeout(finish,1550);
    animations.push(word.animate([
      {opacity:.18,transform:'scale(1.42)',filter:'blur(18px)',offset:0,easing:'cubic-bezier(.2,.75,.25,1)'},
      {opacity:1,transform:'scale(1)',filter:'blur(0px)',offset:.42},
      {opacity:.15,transform:'scale(.78)',filter:'blur(16px)',offset:1}
    ],{duration:1350,fill:'both'}));
    animations.push(caption.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'translateY(0)',offset:.36},{opacity:0,transform:'translateY(-5px)'}],{duration:1300,fill:'both'}));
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
