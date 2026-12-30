;(() => {
  'use strict';
  const page=document.getElementById('command');
  if(!page)return;
  const output=document.getElementById('command-output');
  const form=document.getElementById('command-form');
  const input=document.getElementById('command-input');
  if(!output||!form||!input)return;
  const history=[];let cursor=0,activeSplash=null;
  function line(value,kind='out'){
    const row=document.createElement('div');row.className='cmd-line cmd-'+kind;row.textContent=String(value);output.appendChild(row);
    if(document.body.classList.contains('motion')&&!matchMedia('(prefers-reduced-motion: reduce)').matches){row.style.opacity='0';row.animate([{opacity:0,transform:'translateY(3px)'},{opacity:1,transform:'translateY(0)'}],{duration:160,easing:'cubic-bezier(.22,.61,.36,1)',fill:'both'});}
    output.scrollTop=output.scrollHeight;
  }
  const help=[
    'HELP                         显示本地命令列表',
    'STATUS                       查看 CN-07 模拟状态',
    'WHOAMI                       查看当前模拟人员',
    'ARCHIVES                     列出本地演示档案',
    'READ <编号>                  打开本地演示档案',
    'OPEN HOME|ARCHIVES|STORIES|TOP|PROFILE',
    'ALARM                        切换模拟警报演练',
    'TIME                         查看本机时间',
    'ECHO <文字>                  原样回显文字',
    'HISTORY                      查看本次命令记录',
    'CLEAR                        清空当前终端输出'
  ];
  function execute(raw){
    const source=raw.trim();if(!source)return;
    history.push(source);cursor=history.length;line('CN-07 $ '+source,'input');
    const parts=source.match(/(?:"[^"]*"|'[^']*'|\S+)/g)||[];
    const cmd=(parts.shift()||'').replace(/^['"]|['"]$/g,'').toLowerCase();
    const arg=parts.join(' ').replace(/^['"]|['"]$/g,'');
    switch(cmd){
      case 'help':case '?':help.forEach(x=>line(x));break;
      case 'status':line('SITE-CN-07 / '+(document.body.classList.contains('alert')?'ALERT DRILL':'NOMINAL'));line('THEME / '+(document.body.dataset.theme||'green').toUpperCase());line('NETWORK / LOCAL TERMINAL');break;
      case 'whoami':line((document.getElementById('nickname')?.textContent||'研究员 07')+' / SIMULATED CLEARANCE 02');break;
      case 'time':line(new Date().toLocaleTimeString());break;
      case 'echo':line(arg);break;
      case 'archives':(Array.isArray(files)?files:[]).forEach(f=>line(f[0]+'  /  '+f[1]));break;
      case 'read':{
        const key=(parts[0]||'').toUpperCase();const found=(Array.isArray(files)?files:[]).find(f=>f[0].toUpperCase()===key);
        if(found){line('LOCAL DEMO ARCHIVE / '+found[0]);read(found,'command');}else line('ERR / 本地演示中没有该编号。','error');break;
      }
      case 'alarm':if(typeof alarm==='function'){const next=!document.body.classList.contains('alert');alarm(next);line('DRILL / '+(next?'ENABLED':'DISABLED'));}else line('ERR / 警报控制不可用。','error');break;
      case 'open':{
        const dest=(parts[0]||'').toLowerCase();const routes={home:'home',archives:'library',stories:'stories',top:'top',profile:'profile'};
        if(routes[dest]&&typeof show==='function'){line('ROUTE / '+dest.toUpperCase());show(routes[dest]);}else line('ERR / 可用页面：HOME ARCHIVES STORIES TOP PROFILE。','error');break;
      }
      case 'history':history.forEach((x,i)=>line(String(i+1).padStart(2,'0')+'  '+x));break;
      case 'clear':case 'cls':output.replaceChildren();line('SCiP-NET LOCAL SHELL / READY');break;
      case 'exit':case 'quit':line('SESSION / 返回终端首页');show('home');break;
      default:line('ERR_UNKNOWN_COMMAND / 输入 HELP 查看本地命令。','error');
    }
  }
  function commandTransition(){
    if(!document.body.classList.contains('motion')||matchMedia('(prefers-reduced-motion: reduce)').matches||!Element.prototype.animate)return;
    if(activeSplash)activeSplash.finish();
    const layer=document.createElement('div');layer.className='command-splash';
    const group=document.createElement('div');group.className='command-splash-group';
    const top=document.createElement('small'),word=document.createElement('div'),bottom=document.createElement('small'),skip=document.createElement('button');
    top.textContent='── SCiP-NET / CN-07 ──';word.className='command-splash-word';word.textContent='│  COMMAND  │';bottom.textContent='SIMULATED SHELL / LOCAL ACCESS';skip.className='plain';skip.type='button';skip.textContent='跳过 ›';group.append(top,word,bottom);layer.append(group,skip);document.body.append(layer);document.body.classList.add('starting');
    let done=false;const animations=[];let timer;
    function finish(){if(done)return;done=true;clearTimeout(timer);animations.forEach(a=>a.cancel());document.removeEventListener('keydown',onKey);layer.remove();document.body.classList.remove('starting');if(activeSplash&&activeSplash.layer===layer)activeSplash=null;}
    function onKey(e){if(e.key==='Escape'){e.preventDefault();finish();}}
    activeSplash={layer,finish};skip.addEventListener('click',finish);layer.addEventListener('click',e=>{if(e.target===layer)finish();});document.addEventListener('keydown',onKey);timer=setTimeout(finish,1600);
    const timing={duration:1250,fill:'both'};
    animations.push(word.animate([{opacity:.56,transform:'scale(1.25)',filter:'blur(8px)',easing:'cubic-bezier(.28,.48,.32,1)'},{offset:.37,opacity:1,transform:'scale(1)',filter:'blur(0px)'},{offset:.66,opacity:1,transform:'scale(1)',filter:'blur(0px)',easing:'cubic-bezier(.42,0,.64,1)'},{opacity:0,transform:'scale(.62)',filter:'blur(10px)'}],timing));
    for(const el of [top,bottom])animations.push(el.animate([{opacity:0},{offset:.27,opacity:1},{offset:.75,opacity:1},{opacity:0}],timing));
    animations[0].onfinish=finish;
  }
  form.addEventListener('submit',event=>{event.preventDefault();const value=input.value;input.value='';execute(value);});
  input.addEventListener('keydown',event=>{
    if(event.key==='ArrowUp'){event.preventDefault();if(history.length){cursor=Math.max(0,cursor-1);input.value=history[cursor]||'';}}
    else if(event.key==='ArrowDown'){event.preventDefault();cursor=Math.min(history.length,cursor+1);input.value=history[cursor]||'';}
  });
  page.addEventListener('click',event=>{if(event.target.closest('#command-output'))return;if(event.target===page)input.focus();});
  const priorShow=show;
  show=function(id,y=0){const entering=id==='command'&&page.hidden;priorShow(id,y);if(entering)commandTransition();};
  const style=document.createElement('style');style.textContent='.command-splash{position:fixed;inset:0;z-index:14;display:grid;place-items:center;background:var(--bg);color:var(--ink);text-align:center;padding:20px}.command-splash-group{display:flex;flex-direction:column;align-items:center;gap:22px}.command-splash small{font:11px/1.5 monospace;letter-spacing:.12em;color:var(--muted)}.command-splash-word{font:600 clamp(20px,7vw,42px)/1 monospace;letter-spacing:.16em;white-space:nowrap;border-inline:2px solid currentColor;padding:0 .5em;text-shadow:0 0 20px var(--edge)}.command-splash>button{position:absolute;right:6vw;bottom:max(18px,env(safe-area-inset-bottom));width:auto;min-height:44px;color:var(--muted)}';document.head.append(style);
  line('SCiP-NET LOCAL SHELL / READY');line('仅支持本地演示命令，不执行 Android 或系统 Shell。输入 HELP 查看命令。');
})();
