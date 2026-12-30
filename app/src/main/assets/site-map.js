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
      <svg class="site-map__svg" viewBox="0 0 360 244" role="img" aria-label="CN-07 虚构站点区域示意图">
        <path class="site-map__route" d="M38 120H322M180 28V216M76 62H284V183H76ZM122 62V120M238 62V120M122 183V120M238 183V120"/>
        <path class="site-map__route site-map__route--secondary" d="M76 62V183M284 62V183M76 120H284M122 62V183M238 62V183"/>
        <rect class="site-map__room" x="91" y="75" width="58" height="31" rx="2"/><rect class="site-map__room" x="211" y="75" width="58" height="31" rx="2"/>
        <rect class="site-map__room" x="91" y="136" width="58" height="31" rx="2"/><rect class="site-map__room" x="211" y="136" width="58" height="31" rx="2"/>
        <rect class="site-map__room" x="151" y="95" width="58" height="50" rx="2"/>
        <g class="site-map__zone" data-zone="A"><circle cx="120" cy="90" r="7"/><text x="120" y="95" text-anchor="middle">A</text></g>
        <g class="site-map__zone" data-zone="B"><circle cx="240" cy="90" r="7"/><text x="240" y="95" text-anchor="middle">B</text></g>
        <g class="site-map__zone" data-zone="C"><circle cx="120" cy="151" r="7"/><text x="120" y="156" text-anchor="middle">C</text></g>
        <g class="site-map__zone" data-zone="D"><circle cx="240" cy="151" r="7"/><text x="240" y="156" text-anchor="middle">D</text></g>
        <g class="site-map__zone site-map__zone--hub" data-zone="HUB"><circle cx="180" cy="120" r="8"/><text x="180" y="124" text-anchor="middle">07</text></g>
        <circle class="site-map__beacon" cx="38" cy="120" r="4"/><circle class="site-map__beacon" cx="322" cy="120" r="4"/>
        <text class="site-map__label" x="180" y="19" text-anchor="middle">NORTH / 研究区</text>
        <text class="site-map__label" x="180" y="234" text-anchor="middle">SOUTH / 收容区</text>
        <text class="site-map__gate" x="13" y="109">入口</text><text class="site-map__gate" x="330" y="109">外环</text>
      </svg>
    </div>
    <div class="site-map__legend"><span><i class="site-map__key site-map__key--ok"></i>稳定</span><span><i class="site-map__key site-map__key--watch"></i>观察</span><span><i class="site-map__key site-map__key--alert"></i>警戒</span></div>
    <p class="site-map__message" id="site-map-message" aria-live="polite">区域稳定。地图为 CN-07 模拟示意，不对应真实设施。</p>`;
  station.after(card);
  const style=document.createElement('style');
  style.textContent=`
    #site-map{margin-top:30px;padding-bottom:15px}
    #site-map .site-map__heading{border-bottom:1px solid var(--edge);min-height:44px}
    .site-map__note{margin:9px 0 10px;color:var(--muted);font-size:11px;letter-spacing:.08em}
    .site-map__viewport{overflow:hidden;border:1px solid var(--edge);background:linear-gradient(180deg,#08131033,#10231d80);border-radius:3px;padding:8px}
    .site-map__svg{display:block;width:100%;height:auto;min-height:190px}
    .site-map__route{fill:none;stroke:var(--edge);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
    .site-map__route--secondary{stroke-width:1;stroke-dasharray:3 6;opacity:.7}
    .site-map__room{fill:var(--panel);stroke:var(--edge);stroke-width:1}
    .site-map__zone circle{fill:#10231d;stroke:var(--ink);stroke-width:1.5}
    .site-map__zone text{fill:var(--ink);font:7px monospace}
    .site-map__zone--hub circle{fill:var(--ink);stroke:var(--ink)}
    .site-map__zone--hub text{fill:var(--bg);font-weight:bold}
    .site-map__beacon{fill:var(--ink);opacity:.75}
    .site-map__label,.site-map__gate{fill:var(--muted);font:8px monospace;letter-spacing:.5px}
    .site-map__legend{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px;color:var(--muted);font:10px monospace}
    .site-map__legend span{display:inline-flex;align-items:center;gap:5px}
    .site-map__key{width:7px;height:7px;border-radius:50%;background:var(--ink);display:inline-block}
    .site-map__key--watch{background:#ffd28b}.site-map__key--alert{background:#ff655a}
    .site-map__message{margin:9px 0 0;color:var(--muted);font-size:12px}
    #site-map[data-alert=true] .site-map__zone[data-zone=B] circle,
    #site-map[data-alert=true] .site-map__zone[data-zone=HUB] circle{fill:#ff655a;stroke:#ff998a}
    #site-map[data-alert=true] .site-map__zone[data-zone=B] text,
    #site-map[data-alert=true] .site-map__zone[data-zone=HUB] text{fill:#160b0a}
    #site-map[data-alert=true] .site-map__message{color:var(--ink)}
    @media(prefers-reduced-motion:no-preference){
      .site-map__beacon{animation:site-pulse 2.4s ease-in-out infinite alternate}
      #site-map[data-alert=true] .site-map__zone[data-zone=B] circle{animation:site-alert-pulse .9s ease-in-out infinite alternate}
      @keyframes site-pulse{from{opacity:.38}to{opacity:1}}
      @keyframes site-alert-pulse{from{opacity:.55}to{opacity:1}}
    }
  `;
  document.head.append(style);
  const update=()=>{
    const active=document.body.classList.contains('alert');
    card.dataset.alert=String(active);
    const state=document.getElementById('site-map-state');
    const message=document.getElementById('site-map-message');
    if(state)state.textContent=active?'CN-07 / 警戒演练':'CN-07 / 在线';
    if(message)message.textContent=active?'警戒区域：B 区 / 中央联络节点。状态为演练模拟。':'区域稳定。地图为 CN-07 模拟示意，不对应真实设施。';
  };
  new MutationObserver(update).observe(document.body,{attributes:true,attributeFilter:['class']});
  update();
})();
