/* Run only in the isolated local reader after its document is visible. */
(function(){
 if(location.origin!=='https://appassets.androidplatform.net'||!location.pathname.startsWith('/reading/')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 const body=document.querySelector('article');if(!body)return;
 const walk=document.createTreeWalker(body,NodeFilter.SHOW_TEXT,{acceptNode(n){return n.data.trim()&&!n.parentElement.closest('pre,code,table,details,sup,sub')?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_REJECT;}});
 const parts=[];let count=0,n;
 while(count<220&&(n=walk.nextNode())){const chars=Array.from(n.data);if(!chars.length)continue;const take=Math.min(220-count,chars.length);parts.push([n,chars,take]);count+=take;}
 const changes=[];let timer=0,ended=false;
 function end(){if(ended)return;ended=true;clearTimeout(timer);for(const [wrap,original] of changes)if(wrap.isConnected)wrap.replaceWith(original);for(const e of ['pointerdown','keydown','scroll'])window.removeEventListener(e,end,true);}
 let offset=0;const step=Math.min(11,410/Math.max(count,1));
 try{for(const [original,chars,take] of parts){const wrap=document.createElement('span');const fragment=document.createDocumentFragment();for(let i=0;i<take;i++){const span=document.createElement('span');span.textContent=chars[i];span.animate([{opacity:0},{opacity:1}],{delay:offset++*step,duration:48,fill:'backwards'});fragment.append(span);}if(take<chars.length)fragment.append(chars.slice(take).join(''));wrap.append(fragment);original.replaceWith(wrap);changes.push([wrap,original]);}
 for(const e of ['pointerdown','keydown','scroll'])window.addEventListener(e,end,{capture:true,passive:true});timer=setTimeout(end,Math.ceil(offset*step)+65);}catch(_){end();}
})()
