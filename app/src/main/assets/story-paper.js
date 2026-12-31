;(()=>{
 const css=el('style',`
 #story-paper{position:fixed;inset:0;z-index:40;display:grid;place-items:center;overflow:hidden;background:#09090769;touch-action:none}
 #story-paper[hidden]{display:none!important}
 .paper-pile{position:relative;width:min(76vw,380px);height:min(52dvh,430px);isolation:isolate;transform-style:flat}
 .paper-sheet{position:absolute;inset:0;z-index:3;overflow:hidden;padding:clamp(14px,5vw,30px);border:1px solid #997d54;border-radius:3px;background:repeating-linear-gradient(0deg,#7453290c 0 1px,transparent 1px 5px),linear-gradient(135deg,#f9efd7,#e4cea3);color:#332920;box-shadow:0 14px 40px #0007;font-family:system-ui,sans-serif}
 .paper-sheet small{display:block;border-bottom:1px solid #a18a62;padding-bottom:8px;color:#655337;font:700 11px/1.4 monospace;letter-spacing:.14em}
 .paper-sheet strong,.paper-sheet p{display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere;margin:12px 0 0}
 .paper-sheet strong{font-size:clamp(17px,5vw,28px);line-height:1.22;-webkit-line-clamp:3}
 .paper-sheet p{font-size:clamp(12px,3.7vw,16px);line-height:1.42;-webkit-line-clamp:4}
 .paper-lines{height:49%;margin-top:9%;border-left:2px solid #a1523a48;background:repeating-linear-gradient(transparent 0 18px,#a18a6260 18px 19px)}
 .paper-stamp{position:absolute;right:8%;bottom:8%;border:2px solid #853e34;color:#853e34;padding:5px;transform:rotate(-9deg);font:700 11px monospace}
 `);document.head.append(css);
 const stage=el('div',''),pile=el('div','','paper-pile');stage.id='story-paper';stage.hidden=true;stage.setAttribute('aria-hidden','true');stage.append(pile);document.body.append(stage);
 let active;
 function close(){if(!active)return false;const s=active;active=null;clearTimeout(s.timer);clearTimeout(s.guard);stage.hidden=true;for(const a of pile.getAnimations({subtree:true}))a.cancel();pile.replaceChildren();document.querySelector('main').inert=s.prior;return true;}
 function done(s){if(active!==s||s.sent)return;s.sent=true;clearTimeout(s.timer);clearTimeout(s.guard);window.ScipOnline?.storyPaperDone(s.token);}
 function draw(s){
   if(active!==s||s.sent)return;
   const card=el('div','','paper-sheet'),last=s.ready!==undefined;
   card.append(el('small','SCiP-NET / TALES · '+String(++s.count).padStart(2,'0')));
   if(last){card.dataset.final='true';card.append(el('strong',s.ready||s.title),el('p',s.desc||'官网目录未附简介。'));}else card.append(el('div','','paper-lines'));
   card.append(el('span',last?'已归档 / READY':'调阅中 / FETCH','paper-stamp'));
   // Order whole sheets, not individual 3D planes. Back pages stay opaque.
   [...pile.children].reverse().forEach((old,i)=>{if(i>=2){old.remove();return;}old.style.zIndex=String(2-i);old.style.transform=`translate(${(i+1)*4}px,${(i+1)*6}px) rotate(${i%2?4:-5}deg)`;old.style.filter=`brightness(${.9-i*.13})`;});
   pile.append(card);
   const enter=card.animate([{transform:'perspective(950px) translate3d(78vw,63vh,110px) rotate(35deg) rotateY(-38deg) rotateX(21deg)'},{transform:'perspective(950px) translate3d(0px,0px,0px) rotate(0deg) rotateY(0deg) rotateX(0deg)'}],{duration:400,easing:'cubic-bezier(.16,.82,.25,1)'});
   if(!last){s.timer=setTimeout(()=>draw(s),435);return;}
   enter.finished.then(()=>{if(active!==s||s.sent)return;s.timer=setTimeout(()=>{
     if(active!==s||s.sent)return;const z=Math.max(innerWidth/card.offsetWidth,innerHeight/card.offsetHeight)*1.08;
     card.animate([{transform:'scale(1)',filter:'blur(0px)'},{transform:`scale(${z})`,filter:'blur(7px)'}],{duration:420,easing:'cubic-bezier(.53,.12,.32,1)',fill:'forwards'}).finished.then(()=>done(s),()=>{});
   },600);},()=>{});
 }
 window.__storyPaperStart=(token,title,desc)=>{if(!canMove())return false;close();stopPrint();const main=document.querySelector('main');active={token,title,desc,count:0,prior:main.inert};main.inert=true;stage.hidden=false;try{draw(active);return true;}catch(_){close();return false;}};
 window.__storyPaperReady=(token,title)=>{const s=active;if(!s||s.token!==token)return false;if(s.ready===undefined){s.ready=title;s.guard=setTimeout(()=>done(s),2200);}return true;};
 window.__storyPaperClose=close;
 reduced.addEventListener?.('change',()=>{if(reduced.matches&&active){const s=active;if(s.ready!==undefined)done(s);else close();}});
})();
