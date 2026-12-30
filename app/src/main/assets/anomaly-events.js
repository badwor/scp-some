;(() => {
  'use strict';
  const home=document.getElementById('home'), desk=document.getElementById('desk');
  const main=document.querySelector('main');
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
    <small>包含短暂黑屏和画面剧烈抖动；只在手动触发时播放。支持减少动态效果。</small>
    <p class="anomaly-report" role="status" hidden></p>`;
  const map=document.getElementById('site-map');
  if(map?.parentElement===home)home.insertBefore(lab,map);else home.append(lab);
  const select=lab.querySelector('select'),trigger=lab.querySelector('button'),report=lab.querySelector('p');
  effects.forEach(([id,label],i)=>select.add(new Option(String(i+1).padStart(2,'0')+' / '+label,id)));
  const style=document.createElement('style');
  style.textContent=`
    #anomaly-lab .row{border-bottom:1px solid var(--edge);min-height:44px}
    .anomaly-controls{display:flex;gap:8px;margin:12px 0 8px}.anomaly-controls select{flex:1;min-width:0}.anomaly-controls button{width:auto;white-space:nowrap}
    .anomaly-report{color:var(--muted);font-size:13px;margin:8px 0 0}
    .anomaly-fx{position:fixed;inset:0;z-index:20;pointer-events:none;overflow:hidden}
    .anomaly-fx canvas{display:block;width:100%;height:100%;image-rendering:pixelated}
    .anomaly-fx__text{position:absolute;inset:0;display:grid;place-items:center;color:var(--ink);background:#0008;font:700 clamp(16px,6vw,38px) monospace;letter-spacing:.1em;text-align:center}
  `;
  document.head.append(style);
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let current=null;
  const blocked=()=>document.hidden||home.hidden||desk.hidden||document.body.classList.contains('alert')||document.body.classList.contains('starting')||!!document.querySelector('dialog[open],.alarm-warning,.command-splash');
  function cancel(){if(current)current(false);}
  function play(effect){
    if(current||blocked())return;
    const [id,label,title,detail]=effect;
    const result=()=>{report.hidden=false;report.textContent=title+' / '+detail;if(typeof record==='function')record('异常效果测试 / '+label);};
    if(reduced.matches||!document.body.classList.contains('motion')||!main.animate){result();return;}
    const layer=document.createElement('div');layer.className='anomaly-fx';layer.setAttribute('aria-hidden','true');document.body.append(layer);
    const animations=[], timers=[];
    const animate=(node,frames,duration)=>{const a=node.animate(frames,{duration,fill:'both'});animations.push(a);return a;};
    const after=(fn,delay)=>timers.push(setTimeout(fn,delay));
    const flash=(background,peak,hold,duration)=>{layer.style.background=background;return animate(layer,[{opacity:0},{opacity:peak,offset:.18},{opacity:peak,offset:hold},{opacity:0}],duration);};
    function finish(completed){
      if(current!==finish)return;
      current=null;timers.forEach(clearTimeout);animations.forEach(a=>a.cancel());layer.remove();trigger.disabled=false;
      if(id==='shake'){try{navigator.vibrate?.(0);}catch(_){}}
      if(completed)result();
    }
    current=finish;trigger.disabled=true;report.hidden=true;
    let a;
    try{
      switch(id){
        case 'black':a=flash('#000',1,.52,420);break;
        case 'shake':{
          const offsets=[[0,0],[-14,6],[15,-7],[-12,-5],[12,4],[-8,4],[7,-2],[-4,2],[0,0]];
          a=animate(main,offsets.map(([x,y])=>({transform:`translate(${x}px,${y}px)`})),520);
          try{navigator.vibrate?.([95,45,95]);}catch(_){}break;
        }
        case 'red':a=flash('linear-gradient(120deg,#140407 15%,#b71834 70%,#38030b)',.6,.56,880);break;
        case 'scan':{
          const beam=document.createElement('div');beam.style.cssText='position:absolute;inset:0 0 auto;height:24vh;background:linear-gradient(transparent,#8af3ba33,transparent),repeating-linear-gradient(0deg,transparent 0 4px,#71dba95a 5px,transparent 6px)';layer.append(beam);
          a=animate(beam,[{transform:'translateY(-25vh)'},{transform:'translateY(102vh)'}],1100);break;
        }
        case 'invert':a=animate(main,[{filter:'invert(0)'},{filter:'invert(.78)',offset:.33},{filter:'invert(.78)',offset:.62},{filter:'invert(0)'}],950);break;
        case 'offset':{
          const text=document.createElement('div');text.className='anomaly-fx__text';text.textContent='CN-07 / SIGNAL OFFSET';layer.append(text);
          a=animate(text,[{opacity:0,textShadow:'0 0 transparent'},{opacity:1,textShadow:'-12px 2px #a52f51, 10px -2px #257c83',offset:.3},{opacity:1,textShadow:'7px 2px #a52f51, -5px -2px #257c83',offset:.7},{opacity:0,textShadow:'0 0 transparent'}],920);break;
        }
        case 'power':a=flash('#000',1,.7,1450);break;
        case 'pulse':a=flash('radial-gradient(ellipse at center,transparent 18%,#a13b13 82%,#e96b36)',.72,.38,1250);break;
        case 'noise':{
          const canvas=document.createElement('canvas');canvas.width=160;canvas.height=100;layer.append(canvas);
          const ctx=canvas.getContext('2d');
          if(ctx){const pixels=ctx.createImageData(160,100);for(let i=0;i<pixels.data.length;i+=4){const n=Math.random()*255;pixels.data[i]=n;pixels.data[i+1]=n;pixels.data[i+2]=n;pixels.data[i+3]=255;}ctx.putImageData(pixels,0,0);}
          a=animate(layer,[{opacity:0},{opacity:.32,offset:.28},{opacity:.32,offset:.72},{opacity:0}],870);break;
        }
        case 'scramble':{
          const text=document.createElement('div');text.className='anomaly-fx__text';text.textContent='▒#07 / ▓?∷▒';layer.append(text);
          after(()=>{text.textContent='CN-07 / ▓E?T';},400);after(()=>{text.textContent='CN-07 / RESTORED';},800);
          a=animate(text,[{opacity:0},{opacity:1,offset:.18},{opacity:1,offset:.82},{opacity:0}],1300);break;
        }
      }
      if(a)a.onfinish=()=>finish(true);after(()=>finish(true),1700);
    }catch(_){finish(true);}
  }
  trigger.onclick=()=>{const effect=effects.find(row=>row[0]===select.value);if(effect)play(effect);};
  document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel();});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')cancel();});
  const observer=new MutationObserver(()=>{if(current&&(blocked()||!document.body.classList.contains('motion')))cancel();});
  [document.body,home,desk].forEach(node=>observer.observe(node,{attributes:true,attributeFilter:['class','hidden']}));
  if(reduced.addEventListener)reduced.addEventListener('change',()=>{if(reduced.matches)cancel();});
})();
