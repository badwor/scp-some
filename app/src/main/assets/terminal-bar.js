;(() => {
  const bar=document.getElementById('terminal-bar'), menu=document.getElementById('menu'), desk=document.getElementById('desk');
  if(!bar||!menu||!desk)return;
  const position=()=>Math.max(0,window.scrollY);
  let last=position(), distance=0, frame=0, hold=false;
  let barAnimation=null;
  function hide(away){
    if(bar.classList.contains('terminal-bar-away')===away)return;
    const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
    const from=getComputedStyle(bar).transform;
    if(barAnimation){barAnimation.cancel();barAnimation=null;}
    bar.classList.toggle('terminal-bar-away',away);
    if(reduce||typeof bar.animate!=='function')return;
    const to=getComputedStyle(bar).transform;
    if(from===to)return;
    const animation=bar.animate([{transform:from},{transform:to}],{duration:320,easing:'cubic-bezier(.20,.78,.20,1)'});
    barAnimation=animation;
    animation.onfinish=()=>{if(barAnimation===animation){barAnimation=null;animation.cancel();}};
  }
  function reset(){
    hide(false);distance=0;last=position();hold=true;
    if(frame)cancelAnimationFrame(frame);
    frame=requestAnimationFrame(()=>{frame=0;last=position();hold=false;});
  }
  function readScroll(){
    frame=0;const y=position(), delta=y-last;last=y;
    if(y<=0||menu.hidden){distance=0;hide(false);return;}
    if(!delta)return;
    if(Math.sign(delta)!==Math.sign(distance))distance=0;
    distance+=delta;
    // Ignore tiny reversals and the rounding noise of a fling.
    if(distance>=12&&y>=24){hide(true);distance=0;}
    else if(distance<=-12){hide(false);distance=0;}
  }
  window.addEventListener('scroll',()=>{if(!hold&&!frame)frame=requestAnimationFrame(readScroll);},{passive:true});
  const observe=new MutationObserver(reset);
  for(const node of [menu,desk,...desk.children])observe.observe(node,{attributes:true,attributeFilter:['hidden']});
  window.addEventListener('pageshow',reset);
})();
