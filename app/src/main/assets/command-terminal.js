;(() => {
  'use strict';
  const page=document.getElementById('command');
  if(!page)return;
  const output=document.getElementById('command-output');
  const form=document.getElementById('command-form');
  const input=document.getElementById('command-input');
  if(!output||!form||!input)return;
  const history=[];let cursor=0;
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
  form.addEventListener('submit',event=>{event.preventDefault();const value=input.value;input.value='';execute(value);});
  input.addEventListener('keydown',event=>{
    if(event.key==='ArrowUp'){event.preventDefault();if(history.length){cursor=Math.max(0,cursor-1);input.value=history[cursor]||'';}}
    else if(event.key==='ArrowDown'){event.preventDefault();cursor=Math.min(history.length,cursor+1);input.value=history[cursor]||'';}
  });
  page.addEventListener('click',event=>{if(event.target.closest('#command-output'))return;if(event.target===page)input.focus();});
  line('SCiP-NET LOCAL SHELL / READY');line('仅支持本地演示命令，不执行 Android 或系统 Shell。输入 HELP 查看命令。');
})();
