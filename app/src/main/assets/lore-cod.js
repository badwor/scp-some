
;(()=>{
 const startPaper=window.__storyPaperStart,readyPaper=window.__storyPaperReady,closePaper=window.__storyPaperClose,clearExit=window.__storyExitClear;
 const stage=el('div',''),box=el('section',''),label=el('div','COD / ARCHIVE SESSION','cod-label'),log=el('div','','cod-log');
 stage.id='lore-cod';stage.hidden=true;stage.setAttribute('aria-hidden','true');box.append(label,log);stage.append(box);document.body.append(stage);
 document.head.append(el('style',`
 #lore-cod{position:fixed;inset:0;z-index:42;display:flex;align-items:flex-end;justify-content:center;padding:0 clamp(12px,4vw,34px) 18px;overflow:hidden;touch-action:none}
 #lore-cod[hidden]{display:none!important}
 #lore-cod section{width:min(100%,530px);padding:12px 16px 15px;background:var(--panel);border:1px solid var(--edge);border-top:2px solid var(--ink);border-radius:7px;color:var(--ink);font:13px/1.6 monospace;box-shadow:0 -4px 30px #0007}
 #lore-cod .cod-label{font-size:11px;letter-spacing:.14em;border-bottom:1px solid var(--edge);padding-bottom:5px;margin-bottom:6px}
 #lore-cod .cod-log{max-height:34vh;overflow:auto;overflow-wrap:anywhere}
 #lore-cod .cod-status{color:var(--muted)}
 `));
 const slideIn=320,slideOut=320,openMinimum=1650,readyHold=900,exitSlide=1650;
 let session;
 const line=(text,cls='')=>{log.append(el('div',text,cls));log.scrollTop=log.scrollHeight;};
 function hide(s,keep){
   if(session!==s)return;for(const t of s.timers)clearTimeout(t);s.timers=[];s.animation?.cancel();s.animation=null;
   if(s.main){s.main.inert=s.prior;s.main=null;}stage.hidden=true;s.phase=keep?'reading':'closed';if(!keep){session=null;log.replaceChildren();}
 }
 function later(s,ms,fn){s.timers.push(setTimeout(()=>{if(session===s)fn();},ms));}
 function expose(s){s.main=document.querySelector('main');s.prior=s.main.inert;s.main.inert=true;stage.hidden=false;
   s.animation=box.animate([{transform:'translateY(calc(100% + 32px))'},{transform:'translateY(0)'}],{duration:slideIn,easing:'cubic-bezier(.16,.84,.24,1)'});
 }
 function sendReady(s){if(s.sent)return;s.sent=true;window.ScipOnline?.storyPaperDone(s.token);}
 function handoff(s){
   if(!s.ready||!s.arrived||s.queued)return;
   s.queued=true;line('[ OK ] 正文排版完成');
   later(s,Math.max(readyHold,openMinimum-(performance.now()-s.started)),()=>sendReady(s));
 }
 window.__storyPaperStart=(token,title,desc)=>{
   if(session)hide(session,false);
   if(desc!=='__LORE_COD__')return startPaper(token,title,desc);
   if(!canMove())return false;closePaper();stopPrint();
   const s=session={token,timers:[],phase:'open',started:performance.now()};log.replaceChildren();line('$ cod open '+title);line('[ FETCH ] 正在读取官网并重排正文…','cod-status');
   expose(s);later(s,slideIn,()=>{s.arrived=true;handoff(s);});return true;
 };
 window.__storyPaperReady=(token,title)=>{
   const s=session;if(!s||s.token!==token||s.phase!=='open')return readyPaper(token,title);
   s.ready=true;handoff(s);return true;
 };
 window.__storyPaperClose=()=>{const s=session;if(s?.phase==='open'){hide(s,s.sent===true);return true;}return closePaper();};
 window.__loreCodExit=token=>{
   const s=session;if(!s||s.token!==token||s.phase!=='reading'||!canMove())return false;
   s.phase='exit';expose(s);
   later(s,440,()=>line('$ cod close'));
   later(s,670,()=>line('[ OK ] 会话关闭 · 返回上一级','cod-status'));
   later(s,exitSlide,()=>{
     s.animation=box.animate([{transform:'translateY(0)'},{transform:'translateY(calc(100% + 32px))'}],{duration:slideOut,fill:'forwards',easing:'cubic-bezier(.54,.05,.79,.38)'});
     s.animation.finished.then(()=>{if(session===s){hide(s,false);window.ScipOnline?.storyExitDone(token);}},()=>{});
   });return true;
 };
 reduced.addEventListener?.('change',()=>{
   const s=session;if(!reduced.matches||!s)return;
   if(s.phase==='open'){
     if(s.ready){hide(s,false);sendReady(s);}else hide(s,false);
   }else if(s.phase==='exit'){hide(s,false);window.ScipOnline?.storyExitDone(s.token);}
 });
 window.__storyExitClear=()=>{if(session)hide(session,false);return clearExit();};
})();
