;(() => {
  const bar=document.getElementById('terminal-bar'), menu=document.getElementById('menu'), desk=document.getElementById('desk');
  if(!bar||!menu||!desk)return;
  const position=()=>Math.max(0,window.scrollY);
  let last=position(), distance=0, frame=0, hold=false;
  const hide=away=>bar.classList.toggle('terminal-bar-away',away);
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
