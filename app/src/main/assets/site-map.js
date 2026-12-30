;(() => {
  'use strict';
  const home=document.getElementById('home');
  const station=document.getElementById('station');
  if(!home||!station||document.getElementById('site-map'))return;
  const card=document.createElement('section');
  card.id='site-map';card.className='block site-map';
  card.setAttribute('aria-labelledby','site-map-title');
  card.innerHTML=`
    <div class="row site-map__heading"><h3 id="site-map-title">动态站点地图</h3><span id="site-map-state">CN-07 / 在线</span></div>
    <p class="site-map__note">站点概览 / 模拟区域状态</p>
    <div class="site-map__viewport">
      <svg class="site-map__svg" viewBox="0 0 360 244" role="img" aria-labelledby="site-map-title" aria-describedby="site-map-message">
        <path class="site-map__route" d="M38 120H322M180 28V216M76 62H284V183H76ZM122 62V183M238 62V183"/>
        <path class="site-map__route site-map__route--secondary" d="M76 120H284"/>
        <path class="site-map__evac" data-route="evacuate" d="M240 90H238V120H46M46 120L53 115M46 120L53 125"/>
        <path class="site-map__evac" data-route="check" d="M180 120H314M314 120L307 115M314 120L307 125"/>
        <rect class="site-map__room" data-zone="A" x="91" y="75" width="58" height="31" rx="2"/><rect class="site-map__room" data-zone="B" x="211" y="75" width="58" height="31" rx="2"/>
        <rect class="site-map__room" data-zone="C" x="91" y="136" width="58" height="31" rx="2"/><rect class="site-map__room" data-zone="D" x="211" y="136" width="58" height="31" rx="2"/>
        <rect class="site-map__room" data-zone="HUB" x="151" y="95" width="58" height="50" rx="2"/>
        <g class="site-map__zone" data-zone="A"><circle cx="120" cy="90" r="7"/><text x="120" y="93" text-anchor="middle">A</text></g>
        <g class="site-map__zone" data-zone="B"><circle cx="240" cy="90" r="7"/><text x="240" y="93" text-anchor="middle">B</text></g>
        <g class="site-map__zone" data-zone="C"><circle cx="120" cy="151" r="7"/><text x="120" y="154" text-anchor="middle">C</text></g>
        <g class="site-map__zone" data-zone="D"><circle cx="240" cy="151" r="7"/><text x="240" y="154" text-anchor="middle">D</text></g>
        <g class="site-map__zone site-map__zone--hub" data-zone="HUB"><circle cx="180" cy="120" r="8"/><text x="180" y="123" text-anchor="middle">07</text></g>
        <circle class="site-map__beacon" cx="38" cy="120" r="4"/><circle class="site-map__beacon" cx="322" cy="120" r="4"/>
        <text class="site-map__label" x="180" y="19" text-anchor="middle">NORTH / 研究区</text>
        <text class="site-map__label" x="180" y="234" text-anchor="middle">SOUTH / 收容区</text>
        <text class="site-map__label" x="13" y="109">入口</text><text class="site-map__label" x="330" y="109">外环</text>
      </svg>
    </div>
    <div class="site-map__legend"><span>● 稳定</span><span data-key="watch">● 观察</span><span data-key="alert">● 警戒</span><span data-key="route" hidden>╌ 演练路线</span></div>
    <p class="site-map__message" id="site-map-message" role="status"></p>
    <div class="site-map__controls" hidden><button type="button" data-action="next"></button><button type="button" data-action="end">结束演练</button></div>`;
  station.after(card);
  const style=document.createElement('style');
  style.textContent=`
    #site-map{margin-top:30px;padding-bottom:15px;--map-watch:#ffd28b;--map-alert:#ff7166;--map-route:#9ef2c6}
    #site-map .site-map__heading{border-bottom:1px solid var(--edge);min-height:44px}
    .site-map__note{margin:9px 0 10px;color:var(--muted);font-size:11px;letter-spacing:.08em}
    .site-map__viewport{overflow:hidden;border:1px solid var(--edge);background:linear-gradient(180deg,var(--bg),var(--panel));border-radius:3px;padding:8px}
    .site-map__svg{display:block;width:100%;height:auto;min-height:190px}
    .site-map__route,.site-map__evac{fill:none;stroke:var(--edge);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
    .site-map__route--secondary{stroke-width:1;stroke-dasharray:3 6;opacity:.7}
    .site-map__room{fill:var(--panel);fill-opacity:.8;stroke:var(--edge)}
    .site-map__zone circle{fill:var(--panel);stroke:var(--ink);stroke-width:1.5}
    .site-map__zone text{fill:var(--ink);font:8px monospace}
    .site-map__zone--hub circle,.site-map__beacon{fill:var(--ink)}
    .site-map__zone--hub text{fill:var(--bg);font-weight:bold}
    .site-map__label{fill:var(--muted);font:8px monospace;letter-spacing:.5px}
    .site-map__legend{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px;color:var(--muted);font:11px monospace}
    #site-map [data-key=watch]{color:var(--map-watch)}#site-map [data-key=alert]{color:var(--map-alert)}#site-map [data-key=route]{color:var(--map-route)}
    #site-map [data-status=watch]{--zone-tone:var(--map-watch)}#site-map [data-status=alert]{--zone-tone:var(--map-alert)}
    #site-map .site-map__room[data-status]:not([data-status=ok]){stroke:var(--zone-tone);fill:var(--zone-tone);fill-opacity:.14}
    #site-map .site-map__zone[data-status]:not([data-status=ok]) circle{fill:var(--zone-tone);stroke:var(--zone-tone)}
    #site-map .site-map__zone[data-status]:not([data-status=ok]) text{fill:#160b0a}
    #site-map .site-map__evac{display:none;stroke:var(--map-route);stroke-width:3;stroke-dasharray:5 5}
    #site-map[data-phase=evacuate] [data-route=evacuate],#site-map[data-phase=check] [data-route=check]{display:inline}
    .site-map__message{margin:9px 0 0;color:var(--muted);font-size:12px}
    .site-map__controls{display:flex;gap:8px;margin-top:10px}.site-map__controls button{font-size:13px;text-align:center}
    @media(prefers-reduced-motion:no-preference){body.motion #site-map .site-map__evac{animation:site-route 1.6s linear infinite}@keyframes site-route{to{stroke-dashoffset:-20}}}
  `;
  document.head.append(style);
  const phases=[
    {id:'lock',label:'区域封锁',status:'▲ 区域封锁',zones:{B:'alert',HUB:'watch'},message:'B 区进入模拟封锁，中央节点待命。',next:'发布撤离路线'},
    {id:'evacuate',label:'路线开放',status:'▲ 模拟撤离',zones:{B:'alert',HUB:'watch',C:'watch'},message:'模拟撤离路线：B 区 → 中央走廊 → 西侧入口。',next:'确认撤离完成'},
    {id:'check',label:'复核待命',status:'▲ 解除复核',zones:{B:'watch',HUB:'watch'},message:'撤离结束。复核路线：中央节点 → 东侧外环。确认后可结束演练。',next:'确认解除警报'}
  ];
  const mapState=card.querySelector('#site-map-state'),message=card.querySelector('#site-map-message');
  const routeKey=card.querySelector('[data-key=route]'),controls=card.querySelector('.site-map__controls');
  const next=card.querySelector('[data-action=next]'),end=card.querySelector('[data-action=end]');
  const state=document.getElementById('state');
  let step=-1;
  const active=()=>document.body.classList.contains('alert');
  function render(){
    const phase=step<0?null:phases[step];
    card.dataset.phase=phase?phase.id:'idle';
    card.querySelectorAll('[data-zone]').forEach(node=>{node.dataset.status=phase?.zones[node.dataset.zone]||'ok';});
    mapState.textContent=phase?`演练 ${step+1}/3 · ${phase.label}`:'CN-07 / 在线';
    message.textContent=phase?phase.message:'区域稳定。地图为 CN-07 模拟示意，不对应真实设施。';
    controls.hidden=!phase;routeKey.hidden=step<1;
    if(phase){next.textContent=phase.next;if(state)state.textContent=phase.status;}
  }
  function sync(){const target=active()?Math.max(step,0):-1;if(step!==target){step=target;render();}}
  function finish(){if(active()){alarm(false);record('结束警报演练');}sync();}
  next.addEventListener('click',()=>{
    if(!active()||step<0)return;
    if(step===phases.length-1){finish();return;}
    step++;render();record('演练阶段 / '+phases[step].label);
  });
  end.addEventListener('click',finish);
  new MutationObserver(sync).observe(document.body,{attributes:true,attributeFilter:['class']});
  sync();render();
})();
