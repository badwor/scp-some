;(() => {
  'use strict';
  const home=document.getElementById('home');
  if(!home||document.getElementById('anomaly-lab'))return;
  const events=[
    ['E-01','不存在的楼层','电梯记录出现了「B3.5」。该楼层不在站点地图内。'],
    ['E-02','内部通讯回波','你刚刚收到一封来自自己的未读邮件。'],
    ['E-03','门禁延迟','东侧门禁比系统时间慢了 07 秒。'],
    ['E-04','空白监控格','摄像头 C-07 短暂失去了一帧画面。'],
    ['E-05','错误的站点状态','站点状态报告称：收容系统运行于昨日。'],
    ['E-06','重复人员记录','人员档案中出现了两个相同的模拟编号。'],
    ['E-07','走廊灯语','地下三层的灯，按三短一长的节奏闪了一次。'],
    ['E-08','未知维护单','后勤系统新增一张没有提交人的维修单。'],
    ['E-09','地图外信号','站点外环收到一枚来自地图边界外的信标。'],
    ['E-10','交班簿缺页','操作日志显示：本次会话少了一分钟。']
  ];
  const lab=document.createElement('section');lab.id='anomaly-lab';lab.className='block';lab.innerHTML=`
    <div class="row"><h3>异常事件演练</h3><span>本地测试 / CN-07</span></div>
    <div class="anomaly-controls"><select id="anomaly-select" aria-label="选择异常事件"></select><button id="anomaly-trigger" class="plain" type="button">触发事件</button></div>
    <small>第六项开发预览：手动触发本地异常事件与隐藏彩蛋。</small>`;
  home.append(lab);
  const select=lab.querySelector('#anomaly-select'),trigger=lab.querySelector('#anomaly-trigger');
  events.forEach(([id,title])=>{const o=document.createElement('option');o.value=id;o.textContent=id+' / '+title;select.append(o);});
  const style=document.createElement('style');style.textContent=`
    #anomaly-lab{margin-top:30px;padding-bottom:14px}#anomaly-lab .row{border-bottom:1px solid var(--edge);min-height:44px}.anomaly-controls{display:flex;gap:8px;margin:12px 0 8px}.anomaly-controls select{flex:1;min-width:0}.anomaly-controls button{width:auto;white-space:nowrap;border:1px solid var(--edge);color:var(--ink)}
    .anomaly-event{position:fixed;inset:0;z-index:25;display:grid;place-items:center;background:#000b;color:var(--ink);padding:22px}.anomaly-event__box{width:min(92vw,560px);background:var(--panel);border:1px solid var(--edge);border-left:3px solid var(--ink);padding:20px;box-shadow:0 0 35px #000}.anomaly-event__id{font:12px monospace;letter-spacing:.14em;color:var(--ink)}.anomaly-event h2{margin:13px 0 8px;font-size:24px}.anomaly-event p{margin:0;color:var(--muted);line-height:1.8}.anomaly-event__actions{display:flex;gap:8px;margin-top:18px}.anomaly-event__actions button{width:auto;text-align:center}.anomaly-event__close{background:var(--ink)!important;color:var(--bg)!important}
    @media(prefers-reduced-motion:no-preference){.anomaly-event__box{animation:anomaly-in .28s ease-out}@keyframes anomaly-in{from{opacity:0;transform:translateY(7px);filter:blur(7px)}to{opacity:1;transform:none;filter:none}}}
  `;document.head.append(style);
  function showEvent(event){
    const [id,title,body]=event;const layer=document.createElement('div');layer.className='anomaly-event';layer.setAttribute('role','dialog');layer.setAttribute('aria-modal','true');
    layer.innerHTML=`<div class="anomaly-event__box"><div class="anomaly-event__id">ANOMALY EVENT / ${id}</div><h2>${title}</h2><p>${body}</p><div class="anomaly-event__actions"><button class="anomaly-event__close">记录事件</button><button class="plain anomaly-event__ignore">忽略</button></div></div>`;
    document.body.append(layer);const close=()=>layer.remove();layer.querySelector('.anomaly-event__close').onclick=()=>{if(typeof record==='function')record('异常事件 / '+id);close();};layer.querySelector('.anomaly-event__ignore').onclick=close;layer.onclick=e=>{if(e.target===layer)close();};
  }
  trigger.onclick=()=>showEvent(events.find(x=>x[0]===select.value)||events[0]);
  // Low-frequency automatic event, suppressed after dismissal for one day.
  const key='scp-anomaly-last';let last=Number(localStorage.getItem(key)||0);
  if(Date.now()-last>86400000&&Math.random()<.08){setTimeout(()=>{localStorage.setItem(key,String(Date.now()));showEvent(events[Math.floor(Math.random()*events.length)]);},26000);}
})();
