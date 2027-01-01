;(() => {
  'use strict';
  const areas=[
    {id:'surface',label:'地表',code:'L00 / SURFACE',desc:'地表枢纽 · 对外联络与场区巡检',rooms:[['s1','接入大厅',48,48,94,50],['s2','车辆调度',164,48,88,50],['s3','气象阵列',274,48,83,50],['s4','西侧岗亭',30,139,85,50],['s5','外环信标',285,139,92,50],['s6','地表机房',77,230,106,50],['s7','物流交接',232,230,112,50],['s8','升降平台',150,139,100,59]],links:'M72 120H327M94 98V120M208 98V139M314 98V120M72 120V139M327 120V139M200 198V213H130V230M200 213H288V230'},
    {id:'office',label:'办公区',code:'B01 / OPERATIONS',desc:'行政与指挥 · 通讯、档案及调度',rooms:[['o1','行政前厅',31,43,92,48],['o2','主调度厅',150,34,102,65],['o3','会议室',278,43,92,48],['o4','工牌核验',31,139,92,54],['o5','通讯中心',278,139,92,54],['o6','档案库',31,237,92,51],['o7','值班室',278,237,92,51],['o8','中央升降机',150,137,102,59],['o9','备份阵列',150,237,102,51]],links:'M77 91V237M324 91V237M201 99V137M201 196V237M77 114H324M123 167H150M252 167H278M77 215H324'},
    {id:'light',label:'轻收容区',code:'B02 / LIGHT WING',desc:'B 区与观察廊 · 演练核心楼层',rooms:[['l1','接收缓冲室',26,39,101,51],['l2','交接档案室',149,39,101,51],['l3','检查室',273,39,101,51],['l4','维护控制台',26,140,101,48],['l5','B 区收容阵列',256,128,118,64],['l6','观察廊',265,234,109,49],['l7','西侧入口',26,234,101,49],['l8','中央节点',143,137,93,57],['l9','隔离走廊',143,234,93,49]],links:'M77 90V140M200 90V137M324 90V128M77 114H324M127 164H143M236 164H256M77 188V234M189 194V234M319 192V234M77 214H319',evac:'M315 161H189V213H77V246m-8 -9 8 10 8 -10',check:'M189 166V213H319V246m-8 -9 8 10 8 -10'},
    {id:'heavy',label:'重收容区',code:'B03 / HEAVY WING',desc:'深层阵列 · 分段舱室、独立供电与监测',rooms:[['h1','深层缓冲站',39,41,113,55],['h2','主收容舱',237,33,125,72],['h3','独立电源',23,150,119,49],['h4','远程观测',259,150,117,49],['h5','备用收容舱',34,240,117,55],['h6','隔离前室',250,240,117,55],['h7','深层升降机',155,144,90,65],['h8','完整性监测',150,246,99,49]],links:'M96 96V124H299V105M82 124V150M318 124V150M142 174H155M245 174H259M82 199V240M318 199V240M200 209V246M82 223H318'},
  ];
  const phases=[
    {id:'lock',label:'区域封锁',zones:{l5:'alert',l8:'watch',o2:'watch'},message:'轻收容区 B 区封锁，办公区调度厅待命。',next:'发布演练路线'},
    {id:'evacuate',label:'演练路线开放',zones:{l5:'alert',l8:'watch',l7:'watch',s8:'watch'},message:'演练路线：B 区 → 中央节点 → 西侧入口。',next:'确认演练撤离完成'},
    {id:'check',label:'解除复核',zones:{l5:'watch',l8:'watch',l6:'watch'},message:'复核路线：中央节点 → 东侧观察廊。',next:'确认解除警报'},
  ];
  function status(area,elapsed,marks,phase){
    const tick=Math.floor(elapsed/27), n=(tick*3+areas.indexOf(area)*5)%area.rooms.length;
    const severity={ok:0,watch:1,alert:2}, states={};
    function mark(room,value){if(severity[value]>severity[states[room]||'ok'])states[room]=value;}
    if(tick%4!==0)mark(area.rooms[n][0],'watch');
    for(const item of marks)if(item.region===area.id)mark(item.room,item.state);
    for(const [room,s] of Object.entries(phase?.zones||{}))mark(room,s);
    return states;
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={areas,phases,status};return;}
  const home=$('home'),station=$('station');if(!home||!station||$('site-map'))return;
  const started=Date.now();
  const card=el('section','','block site-map');card.id='site-map';card.setAttribute('aria-labelledby','site-map-title');
  card.innerHTML=`<div class="row"><h3 id="site-map-title">动态站点地图</h3><span id="site-map-state">CN-07 / LIVE</span></div>
    <div class="site-region-tabs" role="group" aria-label="站点区域"></div>
    <div class="site-viewport"><div class="site-blueprint"></div><div class="site-scan" hidden aria-hidden="true"><div><b></b><small>CN-07 / REMAPPING SECTOR</small></div></div></div>
    <div class="site-telemetry"><span class="site-clock"></span><span class="site-room-count"></span><span class="site-event-count"></span></div>
    <p class="site-selection"></p><p class="site-summary" aria-live="polite"></p>
    <div class="site-legend">● 稳定　<span>● 观察</span>　<b>● 警戒</b></div>
    <div class="site-map__controls" hidden><button type="button" data-action="next"></button><button type="button" data-action="end">结束演练</button></div>`;
  station.after(card);
  document.head.append(el('style',`
  #site-map{--watch:#ffd28b;--alert:#ff7367;margin:34px 0 0;padding-bottom:12px}
  .site-region-tabs,.site-telemetry,.site-map__controls{display:flex;gap:5px;margin:10px 0;flex-wrap:wrap}
  .site-region-tabs button,.site-map__controls button{width:auto;flex:1;white-space:nowrap;text-align:center;padding:6px;font-size:12px;min-height:42px}
  .site-region-tabs [aria-pressed=true]{background:var(--ink);color:var(--bg)}
  .site-viewport{position:relative;isolation:isolate;overflow:hidden;min-height:235px;border:1px solid var(--edge);border-radius:5px;background:repeating-linear-gradient(0deg,transparent 0 22px,var(--edge) 23px,transparent 24px),repeating-linear-gradient(90deg,var(--bg) 0 22px,var(--edge) 23px,var(--bg) 24px)}
  .site-blueprint svg{display:block;width:100%;height:auto;min-height:235px;filter:drop-shadow(0 0 8px #83edc323)}
  .site-frame{fill:none;stroke:var(--edge);stroke-dasharray:2 5}.site-corridor{fill:none;stroke:var(--edge);stroke-width:7;stroke-linejoin:round}.site-track{fill:none;stroke:var(--ink);stroke-width:1;stroke-dasharray:2 5;opacity:.55}
  .site-room{--tone:var(--ink);cursor:pointer}.site-room rect{fill:var(--panel);stroke:var(--tone);fill-opacity:.95}.site-room circle{fill:var(--tone)}.site-room text,.site-coord{fill:var(--tone,var(--muted));font:10px monospace}.site-room .site-label{font-size:11px}.site-room[data-status=watch]{--tone:var(--watch)}.site-room[data-status=alert]{--tone:var(--alert)}.site-room[data-status=alert] rect{stroke-width:2}.site-room:focus-visible rect{stroke-width:3}
  .site-evac{fill:none;stroke:#a9ecc9;stroke-width:3;stroke-dasharray:6 4;stroke-linecap:round}
  .site-scan{position:absolute;inset:0;display:grid;place-items:center;z-index:2;pointer-events:none;background:repeating-linear-gradient(0deg,transparent 0 4px,#8fffc51c 4px 5px),radial-gradient(ellipse,#050e0c 18%,#0c2214e8 65%,#15251f65);color:#a7f9d4;text-align:center;font-family:monospace;overflow:hidden}
  .site-scan::before{content:'';position:absolute;inset:4%;border:1px solid #9effca;border-block-width:3px;clip-path:polygon(0 0,100% 0,100% 19%,3% 19%,3% 81%,100% 81%,100% 100%,0 100%)}.site-scan b,.site-scan small{display:block}.site-scan b{font-size:clamp(17px,5vw,31px);letter-spacing:.12em}.site-scan small{color:#98bdaf;font-size:10px;letter-spacing:.18em}
  .site-telemetry span{flex:1 1 auto;padding:5px 7px;border:1px solid var(--edge);font:11px monospace;color:var(--ink)}
  .site-selection,.site-summary,.site-legend{font-size:12px;margin:8px 0;color:var(--muted)}.site-legend span{color:var(--watch)}.site-legend b{color:var(--alert)}
  @media(prefers-reduced-motion:no-preference){body.motion .site-evac{animation:site-dash 1s linear infinite}@keyframes site-dash{to{stroke-dashoffset:-20}}}
  `));
  const tabs=card.querySelector('.site-region-tabs'), plan=card.querySelector('.site-blueprint'), scan=card.querySelector('.site-scan');
  const next=card.querySelector('[data-action=next]'), controls=card.querySelector('.site-map__controls');
  let step=-1,current=0,drawn=-1,room=null,changing=false,seq=0,animationTimer=0,animations=[];
  const isAlert=()=>document.body.classList.contains('alert');
  const buttons=areas.map((area,i)=>{const b=el('button',area.label);b.type='button';b.onclick=()=>choose(i);tabs.append(b);return b;});
  function blueprint(area){
    plan.innerHTML=`<svg viewBox="0 0 400 323" role="group" aria-label="${area.label}平面图"><rect class="site-frame" x="13" y="18" width="374" height="289"/><text class="site-coord" x="20" y="13">${area.code}</text><text class="site-coord" x="380" y="13" text-anchor="end">N ↑ / CN-07</text><path class="site-corridor" d="${area.links}"/><path class="site-track" d="${area.links}"/>${area.rooms.map(([id,label,x,y,w,h],i)=>`<g class="site-room" role="button" tabindex="0" aria-label="${label}" data-room="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="3"/><circle cx="${x+9}" cy="${y+10}" r="2.4"/><text x="${x+15}" y="${y+13}">${String(i+1).padStart(2,'0')}</text><text class="site-label" x="${x+w/2}" y="${y+h/2+9}" text-anchor="middle">${label}</text></g>`).join('')}${area.evac?`<path class="site-evac" data-route="evacuate" d="${area.evac}" hidden/><path class="site-evac" data-route="check" d="${area.check}" hidden/>`:''}</svg>`;
    for(const n of plan.querySelectorAll('[data-room]')){
      n.addEventListener('click',()=>{room=n.dataset.room;paint();});
      n.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();room=n.dataset.room;paint();}});
    }
  }
  function paint(){
    if(changing)return;
    const area=areas[current], elapsed=Math.max(0,Math.floor((Date.now()-started)/1000)), marks=window.__scipSiteIncidents?.()||[], phase=phases[step];
    if(drawn!==current){blueprint(area);drawn=current;}
    const state=status(area,elapsed,marks,phase), selected=area.rooms.find(r=>r[0]===room);
    for(const n of plan.querySelectorAll('[data-room]')){
      const value=state[n.dataset.room]||'ok';n.dataset.status=value;n.setAttribute('aria-label',area.rooms.find(r=>r[0]===n.dataset.room)[1]+' · '+({ok:'稳定',watch:'观察',alert:'警戒'})[value]);
    }
    for(const route of plan.querySelectorAll('[data-route]'))route.toggleAttribute('hidden',route.dataset.route!==phase?.id);
    buttons.forEach((b,i)=>{
      const count=marks.filter(x=>x.region===areas[i].id).length;
      const label=areas[i].label+(count?' · '+count:'');
      if(b.textContent!==label)b.textContent=label;
      b.setAttribute('aria-pressed',String(i===current));
    });
    card.querySelector('.site-clock').textContent='在线 '+[Math.floor(elapsed/3600),Math.floor(elapsed/60)%60,elapsed%60].map(n=>String(n).padStart(2,'0')).join(':');
    card.querySelector('.site-room-count').textContent=area.rooms.length+' 个设施节点';
    card.querySelector('.site-event-count').textContent='本层异常 '+marks.filter(x=>x.region===area.id).length;
    card.querySelector('.site-selection').textContent=selected?selected[1]+' · '+({ok:'稳定',watch:'观察',alert:'警戒'})[state[room]||'ok']:area.desc+'｜点击设施查看状态';
    const summary=phase?.message||'站点通路正常。状态按本次打开应用的时间更新。';
    const line=card.querySelector('.site-summary');if(line.textContent!==summary)line.textContent=summary;
    card.querySelector('#site-map-state').textContent=phase?`演练 ${step+1}/3 · ${phase.label}`:'CN-07 / LIVE';
    controls.hidden=!phase;if(phase){next.textContent=phase.next;$('state').textContent='▲ '+phase.label;}
  }
  function stop(){clearTimeout(animationTimer);for(const a of animations)a.cancel();animations=[];changing=false;scan.hidden=true;}
  function choose(i,withMotion=true){
    if(i===current&&scan.hidden)return;
    stop();const dir=i>=current?1:-1, serial=++seq;current=i;room=null;
    if(!withMotion||!canMove()){paint();return;}
    changing=true;scan.hidden=false;scan.querySelector('b').textContent=areas[i].code;
    animations.push(scan.animate([{clipPath:'inset(48% 0 48%)',opacity:.6},{clipPath:'inset(0 0 0)',opacity:1,offset:.24},{clipPath:'inset(0 0 0)',opacity:1,offset:.56},{clipPath:'inset(0 0 100%)',opacity:1}],{duration:810,easing:'cubic-bezier(.14,.72,.24,1)'}));
    animations.push(plan.animate([{transform:'scale(1) translateY(0)',filter:'blur(0px)'},{transform:`scale(1.38) translateY(${dir*-12}%)`,filter:'blur(6px)'}],{duration:235,fill:'forwards'}));
    animationTimer=setTimeout(()=>{
      if(serial!==seq)return;animations[1].cancel();changing=false;paint();
      animations.push(plan.animate([{transform:`scale(.86) translateY(${dir*14}%)`,filter:'blur(4px)',opacity:.55},{transform:'scale(1) translateY(0)',filter:'blur(0)',opacity:1}],{duration:560,easing:'cubic-bezier(.16,.86,.22,1)'}));
      animationTimer=setTimeout(()=>{if(serial===seq)stop();},590);
    },235);
  }
  function sync(){
    if(isAlert()&&step<0){step=0;choose(2,false);}
    else if(!isAlert()&&step>=0)step=-1;
    paint();
  }
  function finish(){if(isAlert()){alarm(false);record('alarm.drill_complete');}sync();}
  next.onclick=()=>{if(!isAlert()||step<0)return;if(step===phases.length-1){finish();return;}step++;choose(2);paint();record('alarm.drill_step | index='+step);};
  card.querySelector('[data-action=end]').onclick=finish;
  window.__scipRefreshSiteMap=paint;
  reduced.addEventListener?.('change',()=>{if(reduced.matches){++seq;stop();paint();}});
  new MutationObserver(sync).observe(document.body,{attributes:true,attributeFilter:['class']});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)sync();});
  setInterval(()=>{if(!document.hidden&&!home.hidden&&scan.hidden)paint();},1000);
  sync();
})();
