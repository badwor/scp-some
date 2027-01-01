;(() => {
  'use strict';
  // Type, location, and two independent records for each local terminal event.
  const cases={
    black:['地表监控失帧','surface','s4','C-07 在 03 号帧失去画面，时间码未中断。','西侧岗亭的门禁记录未出现对应进出。'],
    shake:['收容门位移回波','heavy','h2','门位计短暂返回两个读数。','相邻舱室仍报告门位不变。'],
    red:['内部线路回传','office','o5','通讯台收到与本机编号相同的发件记录。','发件队列中没有匹配的出站条目。'],
    scan:['维护工单来源异常','light','l4','扫描进程引用一张没有提交人的工单。','维护台保存的工单序号存在断档。'],
    invert:['状态时间戳漂移','office','o2','调度屏把上一周期的状态标为当前。','备份计数器仍在正常递增。'],
    offset:['工牌编号重叠','office','o4','两个终端条目回报同一工牌编号。','人工核验记录只有一条有效刷卡。'],
    power:['电源切换记录缺失','heavy','h3','记录仪离线期间多出一个楼层标记。','备用电源恢复后，电梯停靠清单没有该楼层。'],
    pulse:['照明回路脉冲','light','l6','观察廊照明出现一组未登记的短脉冲。','照明控制台没有同时间的执行指令。'],
    noise:['外环信标不一致','surface','s5','外环收到了未纳入图层的信号。','相邻接收器没有记录到同一帧。'],
    scramble:['交接记录重组','light','l2','交接簿最后一行发生字符替换。','归档副本保有原行，印记时间一致。'],
  };
  function model(saved=[]){
    let entries=(Array.isArray(saved)?saved:[]).filter(e=>e&&Object.prototype.hasOwnProperty.call(cases,e.type)&&typeof e.id==='string'&&Number.isInteger(e.step)&&e.step>=0&&e.step<=2);
    function prune(){const closed=entries.filter(e=>e.step===2).slice(0,24);entries=entries.filter(e=>e.step!==2||closed.includes(e));}
    function add(type,now){
      if(!Object.prototype.hasOwnProperty.call(cases,type))return null;
      const e={type,id:'IR-'+now.toString(36).toUpperCase()+'-'+(entries.filter(x=>x.at===now).length+1),at:now,step:0,seen:false,decision:''};
      entries.unshift(e);prune();return e;
    }
    return {entries:()=>entries,add, advance(e,action){
      if(!entries.includes(e))return false;
      if(e.step===0&&action==='compare')e.step=1;
      else if(e.step===1&&(action==='observe'||action==='archive')){e.step=2;e.decision=action;}
      else return false;
      prune();return true;
    }};
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={model,cases};return;}
  const box=$('incident-actions');if(!box)return;
  const KEY='cn07-incident-mail-v1',store=model(load(KEY,[]));
  const names={surface:'地表',office:'办公区',light:'轻收容区',heavy:'重收容区'};
  let mailTransition=false;
  const persist=()=>save(KEY,store.entries());
  const sync=()=>{renderMails();window.__scipRefreshSiteMap?.();};
  window.__scipSiteIncidents=()=>store.entries().filter(e=>e.step<2||e.decision==='observe'&&Date.now()-(e.closedAt||0)<5*60*1000).map(e=>({region:cases[e.type][1],room:cases[e.type][2],state:e.step===0?'alert':'watch'}));
  window.__scipIncident=type=>{
    const e=store.add(type,Date.now());if(!e)return;
    persist();record('incident.opened | id='+e.id+' type='+type+' region='+cases[type][1]);
    sync();
  };
  const ordinaryUnread=unreadMails;
  unreadMails=function(){return ordinaryUnread()+store.entries().filter(e=>!e.seen).length;};
  function draw(e){
    const [,region,,first,second]=cases[e.type];
    box.replaceChildren();box.hidden=false;
    box.append(el('small',e.id+' · '+names[region]+' · '+new Date(e.at).toLocaleTimeString()));
    box.append(el('p',first));
    if(e.step>=1)box.append(el('p','对照记录：'+second));
    if(e.step===2){box.append(el('p',e.decision==='observe'?'已转入观察。站点地图暂留观察标记，五分钟后自动恢复。':'事件已归档。该事件的地图标记已解除。'));return;}
    const buttons=e.step===0?[['compare','核对第二条记录']]:[['observe','转入观察'],['archive','归档并解除标记']];
    for(const [action,label] of buttons){
      const button=el('button',label);button.type='button';button.onclick=()=>{
        if(!store.advance(e,action))return;
        if(e.step===2)e.closedAt=Date.now();
        persist();record('incident.action | id='+e.id+' action='+action+' step='+e.step);draw(e);sync();
      };box.append(button);
    }
  }
  function open(e){
    savedY=window.scrollY;e.seen=true;persist();
    $('sender').textContent='CN-07 值班台 / 事件回执';$('subject').textContent=cases[e.type][0];
    $('letter').textContent='站点异常已登记。请在本通讯内核对记录并提交处置。';
    mailTransition=true;try{show('mail');}finally{mailTransition=false;}
    draw(e);
  }
  const ordinaryRender=renderMails;
  renderMails=function(){
    ordinaryRender();const frag=document.createDocumentFragment();
    for(const e of store.entries()){
      const subject=cases[e.type][0],status=e.step===2?'已结案':'待处理';
      const button=el('button',(e.seen?'○　':'●　')+'异常回执 · '+subject,'item incident-mail');
      button.type='button';button.append(el('small',e.id+' / '+names[cases[e.type][1]]+' / '+status));button.onclick=()=>open(e);frag.append(button);
    }
    $('mailList').prepend(frag);
  };
  const previous=show;
  show=function(id,...args){
    if(id!=='mail'||!mailTransition)box.hidden=true;
    return previous.call(this,id,...args);
  };
})();
