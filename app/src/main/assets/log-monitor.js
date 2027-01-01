;(()=>{
 const layer=$('log-monitor'),screen=$('log-screen'),page=$('logs'),content=$('log-screen-content'),output=$('log-screen-cod');
 const close=$('log-monitor-close'),progress=$('log-monitor-progress'),fill=progress.firstElementChild,main=document.querySelector('main');
 const frames=[{transform:'translate3d(101%, 105%, 0) rotate(27deg) scale(.72)'},{transform:'translate3d(0, 0, 0) rotate(0deg) scale(1)'}];
 const boot=[
   '$ cod boot --target=operations-monitor',
   '[  OK  ] Display controller online',
   '[ INIT ] Loading terminal profile',
   '[  OK  ] Viewport and character grid ready',
   '[ INIT ] Attaching local journal service',
   '[  OK  ] Session clock synchronized',
   '[ INIT ] Indexing cold-start markers',
   '[  OK  ] Historical entries available for replay',
   '[ INIT ] Preparing read-only log viewport',
   '[  OK  ] Export interface registered',
   '[ DONE ] Startup complete / switching display'
 ];
 let active=null,claimed=false;
 function claimBoot(){
   try{if(window.ScipOnline?.claimLogMonitorBoot)return window.ScipOnline.claimLogMonitorBoot()===true;}catch(_){}
   if(claimed)return false;claimed=true;return true;
 }
 function phase(s,state){s.phase=state;layer.dataset.phase=state;content.hidden=state!=='live'&&state!=='preview';content.inert=state!=='live';output.hidden=state==='live'||state==='preview'||state==='black';progress.hidden=state!=='closing'&&state!=='out';}
 function later(s,ms,fn){const t=setTimeout(()=>{s.timers.delete(t);if(active===s)fn();},ms);s.timers.add(t);return t;}
 function stop(s){for(const t of s.timers)clearTimeout(t);s.timers.clear();for(const a of s.animations)a.cancel();s.animations.clear();}
 function play(s,node,keyframes,options,next){
   let animation;
   try{animation=node.animate(keyframes,options);s.animations.add(animation);}catch(_){next();return;}
   let done=false;
   function finish(){if(done||active!==s)return;done=true;clearTimeout(guard);s.timers.delete(guard);next();}
   const guard=later(s,options.duration+110,finish);
   animation.finished.then(finish,()=>{});
 }
 function live(s){stop(s);phase(s,'live');document.body.classList.remove('log-monitor-moving');close.focus({preventScroll:true});}
 function reset(s){
   if(active!==s)return;active=null;stop(s);layer.hidden=page.hidden=true;delete layer.dataset.phase;
   document.documentElement.classList.remove('log-monitor-open');document.body.classList.remove('log-monitor-moving');
   main.inert=s.prior;window.scrollTo(0,s.y);if(s.focus?.isConnected)s.focus.focus({preventScroll:true});
 }
 function bootLog(s){
   phase(s,'boot');let i=0;
   function next(){
     output.textContent+='\n'+boot[i++];
     if(i<boot.length)later(s,135+(i%3)*38,next);
     else later(s,330,()=>{phase(s,'black');later(s,115,()=>live(s));});
   }
   later(s,140,next);
 }
 function open(){
   if(active)return;
   const motion=canMove(),first=claimBoot(),startBoot=first&&motion;
   stopPrint();cancelTransition();window.__cancelRoomSplash?.();window.__cancelRoomCard?.();
   const s=active={prior:main.inert,focus:document.activeElement,y:window.scrollY,timers:new Set(),animations:new Set()};
   output.textContent='> AWAITING COMMAND...';progress.hidden=true;$('log-screen-scroll').scrollTop=0;
   main.inert=true;layer.hidden=page.hidden=false;document.documentElement.classList.add('log-monitor-open');
   record('navigation.open | page=logs');window.__scipLogRefresh?.();
   if(!motion){live(s);return;}
   document.body.classList.add('log-monitor-moving');phase(s,startBoot?'waiting':'preview');page.focus({preventScroll:true});
   play(s,screen,frames,{duration:760,easing:'cubic-bezier(.18,.73,.24,1)',fill:'both'},()=>{
     if(s.leave){shutdown(s);return;}
     if(startBoot)bootLog(s);else live(s);
   });
 }
 function shutdown(s){
   stop(s);output.textContent='> CLOSING OPERATIONS MONITOR...';phase(s,'closing');
   document.body.classList.add('log-monitor-moving');
   play(s,fill,[{transform:'scaleX(0)'},{transform:'scaleX(1)'}],{duration:760,easing:'linear',fill:'both'},()=>{
     phase(s,'out');
     play(s,screen,frames,{duration:760,easing:'cubic-bezier(.18,.73,.24,1)',direction:'reverse',fill:'both'},()=>reset(s));
   });
 }
 function back(){
   const s=active;if(!s)return false;
   if(!canMove()||s.leave||s.phase==='closing'||s.phase==='out'){reset(s);return true;}
   record('navigation.close | page=logs');
   if(s.phase==='waiting'||s.phase==='preview'){s.leave=true;return true;}
   shutdown(s);return true;
 }
 // A warm entry shows the actual log while the monitor is still rotating.
 // Its controls cannot be used until the motion is over.
 window.__scipLogMonitorBack=back;
 close.onclick=back;
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&back()){e.preventDefault();e.stopPropagation();}},true);
 reduced.addEventListener?.('change',()=>{
   const s=active;if(!s||!reduced.matches)return;
   if(s.leave||s.phase==='closing'||s.phase==='out')reset(s);else live(s);
 });
 const previousShow=show;
 show=function(id,...args){
   if(id==='logs'){open();return;}
   if(active)reset(active);
   return previousShow.call(this,id,...args);
 };
})();
