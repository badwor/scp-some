;(() => {
  'use strict';
  const home=document.getElementById('home'), desk=document.getElementById('desk'), main=document.querySelector('main');
  if(!home||!desk||!main||document.getElementById('anomaly-lab'))return;
  const effects=[
    ['black','闪黑','空白监控格','摄像头 C-07 短暂丢失画面。'],
    ['shake','剧烈震动','门禁冲击回波','东侧门禁记录了一次不存在的冲击。'],
    ['red','红色信号','内部通讯回波','一封未读邮件的发件人是你自己。'],
    ['scan','终端扫描线','未知维护单','扫描程序由一张没有提交人的维护单启动。'],
    ['invert','色彩反转','错误的站点状态','收容系统报告称：运行于昨日。'],
    ['offset','字符错位','重复人员记录','两个模拟人员编号发生重叠。'],
    ['power','断电黑屏','不存在的楼层','电源恢复后，电梯记录多出一个 B3.5。'],
    ['pulse','警报脉冲','走廊灯语','应急灯回路收到一条无法识别的信号。'],
    ['noise','画面噪声','地图外信号','外环接收到了地图之外的信标。'],
    ['scramble','乱码重组','交班簿缺页','本次会话的最后一行曾被覆写。']
  ];
  const lab=document.createElement('section');lab.id='anomaly-lab';lab.className='block';
  lab.innerHTML=`<div class="row"><h3>异常效果测试</h3><span>临时 / CN-07</span></div>
    <div class="anomaly-controls"><select aria-label="选择异常效果"></select><button type="button">触发效果</button></div>
    <small>仅手动播放，包含短暂黑屏、反色和剧烈画面抖动。</small>`;
  const map=document.getElementById('site-map');
  if(map?.parentElement===home)home.insertBefore(lab,map);else home.append(lab);
  const select=lab.querySelector('select'),trigger=lab.querySelector('button');
  effects.forEach(([id,label],i)=>select.add(new Option(String(i+1).padStart(2,'0')+' / '+label,id)));
  const style=document.createElement('style');
  style.textContent=`
    #anomaly-lab .row{border-bottom:1px solid var(--edge);min-height:44px}
    .anomaly-controls{display:flex;gap:8px;margin:12px 0 8px}.anomaly-controls select{flex:1;min-width:0}.anomaly-controls button{width:auto;white-space:nowrap}
    .anomaly-fx{position:fixed;inset:0;z-index:20;pointer-events:none;overflow:hidden}
    body.anomaly-running{overflow-x:clip}
    .anomaly-fx canvas{display:block;width:100%;height:100%;image-rendering:pixelated}
    .anomaly-recovery{position:absolute;inset:0;display:grid;place-items:center;background:#000;color:var(--ink);font:12px/1.8 monospace;padding:24px}
    .anomaly-recovery div{width:min(100%,310px);white-space:pre-line;border-left:2px solid var(--ink);padding-left:12px}
    .anomaly-toast{position:fixed;right:12px;bottom:max(16px,env(safe-area-inset-bottom));z-index:22;width:min(calc(100% - 24px),390px);background:var(--panel);border:1px solid var(--edge);border-radius:8px;box-shadow:0 6px 24px #0008;overflow:hidden;padding:13px 14px 13px 50px;color:var(--ink)}
    .anomaly-toast button{position:absolute;top:3px;left:3px;width:40px;height:44px;min-height:44px;display:grid;place-items:center;padding:0;border:0;background:none;font:20px monospace;color:var(--muted)}
    .anomaly-toast strong{display:block;font-size:14px}.anomaly-toast p{margin:4px 0 0;color:var(--muted);font-size:13px;line-height:1.55}
    .anomaly-toast__track{position:absolute;bottom:0;left:0;right:0;height:3px;background:var(--edge)}
    .anomaly-toast__track i{display:block;height:100%;background:var(--ink);transform-origin:left center}
  `;
  document.head.append(style);
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const motion=()=>!reduced.matches&&document.body.classList.contains('motion');
  const blocked=()=>document.hidden||home.hidden||desk.hidden||document.body.classList.contains('alert')||document.body.classList.contains('starting')||!!document.querySelector('dialog[open],.alarm-warning,.command-splash');
  let current=null,closeToast=null;
  function dismissToast(){if(closeToast)closeToast();}
  function notify(title,detail){
    dismissToast();
    const box=document.createElement('div');box.className='anomaly-toast';
    box.innerHTML='<button type="button" aria-label="关闭异常通知">×</button><div role="status"><strong></strong><p></p></div><div class="anomaly-toast__track" aria-hidden="true"><i></i></div>';
    document.body.append(box);
    box.querySelector('strong').textContent=title;box.querySelector('p').textContent=detail;
    const duration=5500, bar=box.querySelector('i'), animations=[];
    let timer,progressTimer;
    function close(){if(closeToast!==close)return;closeToast=null;clearTimeout(timer);clearInterval(progressTimer);animations.forEach(a=>a.cancel());box.remove();}
    closeToast=close; box.querySelector('button').onclick=close;timer=setTimeout(close,duration);
    if(motion()&&box.animate){
      animations.push(box.animate([{transform:'translateX(calc(100% + 16px))'},{transform:'translateX(0)'}],{duration:350,easing:'cubic-bezier(.18,.85,.26,1)'}));
      animations.push(bar.animate([{transform:'scaleX(1)'},{transform:'scaleX(0)'}],{duration,fill:'forwards'}));
    }else{
      const start=performance.now();progressTimer=setInterval(()=>{bar.style.width=(100*Math.max(0,1-(performance.now()-start)/duration))+'%';},250);
    }
  }
  function cancel(){if(current)current(false);}
  function play([id,label,title,detail]){
    if(current||blocked())return;
    dismissToast();
    const result=()=>{notify(title,detail);if(typeof record==='function')record('异常效果测试 / '+label);};
    if(!motion()||!main.animate){result();return;}
    const layer=document.createElement('div');layer.className='anomaly-fx';layer.setAttribute('aria-hidden','true');document.body.append(layer);
    const animations=[],timers=[],cleanup=[];
    const animate=(node,frames,duration)=>{const a=node.animate(frames,{duration,fill:'both'});animations.push(a);return a;};
    const after=(fn,delay)=>timers.push(setTimeout(fn,delay));
    function finish(completed){
      if(current!==finish)return;
      current=null;timers.forEach(clearTimeout);animations.forEach(a=>a.cancel());cleanup.forEach(fn=>fn());layer.remove();trigger.disabled=false;document.body.classList.remove('anomaly-running');
      if(completed&&!blocked())result();
    }
    function done(ms){after(()=>finish(true),ms);}
    function glitch(){
      const shifts=[[-9,2],[6,-2],[-3,1],[0,0]];
      animate(main,shifts.map(([x,y],i)=>({transform:`translate(${x}px,${y}px)`,filter:i===3?'none':'blur(.8px)',easing:'steps(1,end)'})),112);
    }
    function visibleText(){
      const walker=document.createTreeWalker(main,NodeFilter.SHOW_TEXT),out=[];
      for(let n;(n=walker.nextNode())&&out.length<90;){
        if(!n.nodeValue.trim()||n.parentElement.closest('script,style,select,svg,dialog,[hidden]'))continue;
        const range=document.createRange();range.selectNodeContents(n);const r=range.getBoundingClientRect();
        if(r.width>0&&r.height>0&&r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth)out.push({node:n,original:n.nodeValue,value:null});
      }return out;
    }
    function distort(scramble){
      const nodes=visibleText(), shifted=new Map();
      function restore(){nodes.forEach(row=>{if(row.node.nodeValue===row.value)row.node.nodeValue=row.original;});}
      function set(row,text){if(row.value===null||row.node.nodeValue===row.value){row.node.nodeValue=text;row.value=text;}}
      cleanup.push(restore,()=>shifted.forEach(a=>a.cancel()));
      glitch();
      after(()=>{
        nodes.forEach((row,i)=>{
          const chars=Array.from(row.original);
          if(scramble){set(row,chars.map((c,j)=>/\s/.test(c)?c:('▓▒░#∷?'[(j+i)%6])).join(''));}
          else{
            for(let j=1;j+1<chars.length;j+=3){if(!/\s/.test(chars[j]+chars[j+1]))[chars[j],chars[j+1]]=[chars[j+1],chars[j]];}
            set(row,chars.join(''));
            const el=row.node.parentElement;if(!shifted.has(el))shifted.set(el,animate(el,[{position:'relative',left:`${i%2?6:-7}px`,top:`${i%3-1}px`,textShadow:'-2px 0 #a52f51, 2px 0 #257c83'}],1150));
          }
        });
      },110);
      if(scramble)for(const [delay,fraction] of [[560,.26],[850,.52],[1110,.77]])after(()=>{
        nodes.forEach(row=>{if(row.value===null)return;const chars=Array.from(row.original);const cut=Math.ceil(chars.length*fraction);set(row,chars.slice(0,cut).join('')+Array.from(row.value).slice(cut).join(''));});
      },delay);
      const recover=scramble?1370:1080;
      after(()=>{glitch();restore();shifted.forEach(a=>a.cancel());},recover);
      done(recover+140);
    }
    current=finish;trigger.disabled=true;document.body.classList.add('anomaly-running');
    try{
      switch(id){
        case 'black':
          layer.style.background='#000';after(()=>{layer.style.visibility='hidden';},115);after(()=>{layer.style.visibility='visible';},520);after(()=>{layer.style.visibility='hidden';},665);done(750);break;
        case 'shake':{
          const path=[[0,0,0,0],[-29,13,-1.3,3.6],[34,-16,1.2,4.5],[-31,-10,-1.1,3.3],[26,14,.85,3.5],[-21,8,-.9,2.8],[17,-9,.65,2.2],[-12,6,-.5,1.5],[8,2,.35,1],[-4,-2,-.2,.5],[0,0,0,0]];
          animate(main,path.map(([x,y,r,b])=>({transform:`translate(${x}px,${y}px) rotate(${r}deg)`,filter:`blur(${b}px) drop-shadow(${-x*.32}px ${-y*.24}px ${b*.65}px #93ffba33)`})),630);
          try{navigator.vibrate?.([125,35,110,30,65]);}catch(_){}cleanup.push(()=>{try{navigator.vibrate?.(0);}catch(_){}});done(630);break;
        }
        case 'red':layer.style.background='linear-gradient(120deg,#140407 15%,#b71834 70%,#38030b)';animate(layer,[{opacity:0},{opacity:.6,offset:.18},{opacity:.6,offset:.56},{opacity:0}],880);done(880);break;
        case 'scan':{
          const beam=document.createElement('div');beam.style.cssText='position:absolute;inset:0 0 auto;height:24vh;background:linear-gradient(transparent,#8af3ba22,transparent),repeating-linear-gradient(0deg,transparent 0 4px,#71dba95a 5px,transparent 6px);border-bottom:1px solid #8af3ba80';layer.append(beam);
          animate(beam,[{transform:'translateY(-25vh)'},{transform:'translateY(102vh)'}],2900);done(2900);break;
        }
        case 'invert':animate(document.documentElement,[{filter:'invert(1)'},{filter:'invert(1)'}],730);done(730);break;
        case 'offset':distort(false);break;
        case 'scramble':distort(true);break;
        case 'power':{
          layer.style.background='#000';const boot=document.createElement('div');boot.className='anomaly-recovery';const text=document.createElement('div');boot.append(text);boot.hidden=true;layer.append(boot);
          after(()=>{boot.hidden=false;text.textContent='CN-07 / POWER RESTORED';},920);
          after(()=>{text.textContent+='\n> 重新挂载本地终端…';},1210);
          after(()=>{text.textContent+='\n> 检查显示缓冲区  [OK]';},1510);
          after(()=>{text.textContent+='\n> RESUME SESSION';},1810);done(2220);break;
        }
        case 'pulse':{
          const ring=document.createElement('div');ring.style.cssText='position:absolute;left:50%;top:50%;width:104px;height:104px;border:2px solid #ff6b58;border-radius:50%;box-shadow:0 0 15px #ff3f3388,inset 0 0 9px #ff4a3355';layer.append(ring);
          animate(ring,[{transform:'translate(-50%,-50%) scale(.45)',opacity:1},{transform:'translate(-50%,-50%) scale(6)',opacity:.65,offset:.6},{transform:'translate(-50%,-50%) scale(10)',opacity:0}],520);done(520);break;
        }
        case 'noise':{
          const canvas=document.createElement('canvas');canvas.width=180;canvas.height=112;canvas.style.opacity='.36';layer.append(canvas);
          animate(main,[{filter:'blur(2.4px) contrast(1.18)'},{filter:'blur(2.4px) contrast(1.18)'}],1050);
          const ctx=canvas.getContext('2d');if(ctx){
            const pixels=ctx.createImageData(canvas.width,canvas.height);
            function refresh(){const data=pixels.data;for(let i=0;i<data.length;i+=4){const n=75+Math.random()*100;data[i]=n;data[i+1]=n;data[i+2]=n;data[i+3]=255;}ctx.putImageData(pixels,0,0);ctx.fillStyle='#80808055';ctx.fillRect(0,Math.random()*canvas.height,canvas.width,4);}
            refresh();const interval=setInterval(refresh,75);cleanup.push(()=>clearInterval(interval));
          }done(1050);break;
        }
        default:finish(false);break;
      }
    }catch(_){finish(false);}
  }
  trigger.onclick=()=>{const effect=effects.find(row=>row[0]===select.value);if(effect)play(effect);};
  document.addEventListener('visibilitychange',()=>{if(document.hidden){cancel();dismissToast();}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){cancel();dismissToast();}});
  const observer=new MutationObserver(()=>{if(blocked()){cancel();dismissToast();}else if(current&&!motion())cancel();});
  [document.body,home,desk,document.getElementById('drawer')].filter(Boolean).forEach(node=>observer.observe(node,{attributes:true,attributeFilter:['class','hidden','open']}));
  if(reduced.addEventListener)reduced.addEventListener('change',()=>{if(reduced.matches){cancel();dismissToast();}});
})();
