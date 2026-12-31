;(()=>{
 if(!location.pathname.startsWith('/reading/')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 const nodes=document.querySelectorAll('article :is(h1,h2,h3,h4,p,li,blockquote,pre,table,figure,details),article > div:not(:has(p,li,div))');
 let delay=0;
 for(const n of nodes){
   const b=n.getBoundingClientRect();if(!b.height||b.bottom<0||b.top>innerHeight+40||n.parentElement.closest('li,blockquote,figure,details'))continue;
   const count=Math.min(18,Math.max(1,Math.round(b.height/(parseFloat(getComputedStyle(n).lineHeight)||22))));
   const time=Math.min(360,Math.max(70,count*32));
   n.animate([{clipPath:'inset(0 0 100% 0)'},{clipPath:'inset(0 0 0 0)'}],{duration:time,delay,easing:`steps(${count},end)`,fill:'backwards'});
   delay=Math.min(430,delay+Math.min(time,100));
 }
})();
