from pathlib import Path
import re
import shutil
import subprocess
import tempfile

h=Path('index.html');s=h.read_text(encoding='utf-8')
def rep(old,new):
    global s
    assert old in s, old
    s=s.replace(old,new,1)
def remove(pattern,n=1):
    global s
    s,count=re.subn(pattern,'',s,flags=re.M)
    assert count==n,(pattern,count)
if 'const files=[' in s:
    i=s.index('const files=['); j=s.index('const mails=',i)
    assert len(re.findall(r"\['(?:DEMO|TALE)-\d+'",s[i:j]))==6
    s=s[:i]+s[j:]
    remove(r'<div class="block" id="recents"[^\n]*\n')
    remove(r'<label class="setting">最近调阅<input[^>]*id="showRecent"[^>]*></label>')
    remove(r'<div id="local"[^\n]*?(?=</section>)')
    remove(r'<section class="page" id="detail"[^\n]*\n')
    rep('<div class="pair"><button id="official">中文分部</button><button id="offline">本地演示</button></div>','')
    rep('<span>本地原创</span>','<span>中文维基</span>')
    rep('<h3>终端新文</h3>','<h3>精选档案</h3>')
    for card in ('latest','random'):
        rep('id="'+card+'"></button>','id="'+card+'" disabled><span class="excerpt">正在获取在线内容…</span></button>')
    rep("let originPage='home',savedY=0,pick,current,mode='library';","let savedY=0,mode='library';")
    rep('let hist=load(KEY).filter(x=>files.some(f=>f[0]===x?.code)),seen=load(MAIL);',r"let seen=load(MAIL);const oldHistory=load(KEY);if(Array.isArray(oldHistory)){const kept=oldHistory.filter(x=>!/^(?:DEMO|TALE)-\d+$/.test(x?.code||''));if(kept.length!==oldHistory.length)save(KEY,kept)}")
    rep('showRecent:true,','');rep("$('recents').hidden=!prefs.showRecent||!hist.length;",'')
    remove(r'^function track\(\).*\n');remove(r"^window\.addEventListener\('pagehide',track\).*\n")
    rep('let onlineMode=true,frame=null','let frame=null')
    i=s.index('function libraryView(');j=s.index('function homeCaption()',i)
    s=s[:i]+'''function libraryView(){
 $('lookup').hidden=mode!=='library';$('err').textContent='';$('source').textContent=mode==='library'?'编号直达 · 纯数字为 SCP，中文原创请加 CN。':'来源：SCP 基金会中文维基';$('links').replaceChildren();
 for(const [slug,label,note] of catalog[mode]){const b=el('button',label+'　›');b.append(el('small',note));b.onclick=()=>openWiki(slug,label);$('links').append(b)}
}
'''+s[j:]
    remove(r'^ if\(current\)return .*\n');rep('stopPrint();track();','stopPrint();');rep('const returning=!!current;current=null;','')
    rep("if(mode!==id)$('q').value='';",'');rep('libraryView(returning&&originPage===mode?false:true)','libraryView()');rep("(id==='detail'?originPage:id)",'id');rep('renderRecent();renderMails()','renderMails()')
    remove(r'^function (?:read\(f,|renderRecent\(|render\(|shuffle\().*\n',4)
    remove(r'^function preview\(id,f\)[\s\S]*?\}\n',2)
    rep("preview('latest',files[0]);shuffle();",'')
    rep("()=>current?show(originPage,savedY):show('home',$('mail').hidden?0:savedY);$('shuffle').onclick=shuffle;$('q').oninput=render;","()=>show('home',$('mail').hidden?0:savedY);")
    remove(r"^\$\('clearHistory'\)\.onclick=.*\n");rep('track();current=null;','');rep("$('q').value='';",'')
    i=s.index('window.__onlineHomeApply=');j=s.index('</script>',i)
    s=s[:i]+r'''window.__onlineHomeApply=function(featured,random){
  function put(id,data,label){
    const card=document.getElementById(id);if(!card)return;
    if(!data||data.online!==true||!/^https:\/\/scp-wiki-cn\.wikidot\.com\/(?:[a-z0-9][a-z0-9_-]{0,31}:)?[a-z0-9][a-z0-9_-]{0,159}$/.test(data.url||'')){
      if(card.disabled)card.replaceChildren(el('span','在线内容暂不可用，可稍后重试。','excerpt'));
      return;
    }
    card.replaceChildren(el('strong',data.title||'在线档案'),el('small',(data.code||'ONLINE')+' · 官网在线'),el('span',data.excerpt||'暂无在线摘要。','excerpt'),el('span','在线调阅 ↗','read'));
    card.disabled=false;
    card.onclick=()=>{if(window.ScipOnline&&window.ScipOnline.open)window.ScipOnline.open(data.url,id);else openWiki(new URL(data.url).pathname.slice(1),data.title||label);};
    card.setAttribute('aria-label',label+'：'+(data.title||'在线档案'));
  }
  put('latest',featured,'精选档案');put('random',random,'随机摘录');
  clearTimeout(homeRefreshTimeout);$('shuffle').disabled=false;
};
let homeRefreshTimeout;
$('shuffle').onclick=()=>{
  if(!window.ScipOnline){window.__onlineHomeApply(null,null);return;}
  $('shuffle').disabled=true;
  homeRefreshTimeout=setTimeout(()=>window.__onlineHomeApply(null,null),25000);
  window.ScipOnline.refresh();
};
'''+s[j:]
    h.write_text(s,encoding='utf-8')

assets=Path('app/src/main/assets')
c=assets/'command-terminal.js';t=c.read_text(encoding='utf-8')
if 'Array.isArray(files)' in t:
    t=t.replace('列出本地演示档案','打开在线档案入口').replace('打开本地演示档案','按编号调阅在线档案')
    t=re.sub(r"      case 'archives':.*?(?=      case 'alarm':)",'''      case 'archives':show('library');break;
      case 'read':{
        const slug=project(parts[0]||'');
        if(slug){line('ONLINE ARCHIVE / '+slug.toUpperCase());openWiki(slug,slug.toUpperCase());}
        else line('ERR / 请输入项目编号，例如 SCP-173 或 CN-002。','error');
        break;
      }
''',t,count=1,flags=re.S)
    c.write_text(t,encoding='utf-8')
r=assets/'reading-rooms.js';t=r.read_text(encoding='utf-8');r.write_text(t.replace('；本地演示评分另列。','。'),encoding='utf-8')
leftover=re.search(r'\b(?:DEMO|TALE)-\d+|本地演示|本地原创|const files=|function preview\(',s+c.read_text()+r.read_text());assert not leftover,leftover

start=s.index('function mountWiki(');end=s.index("$('wikiHome').onclick",start)
page=s[:start]+"function openWiki(slug,label){window.testRoute=slug;}\n"+s[end:]
page=page.replace('<section class="page" id="logs"', '<section id="command" hidden><div id="command-output"></div><form id="command-form"><input id="command-input"></form></section><section class="page" id="logs"',1)
i=page.rindex('</script>');page=page[:i]+'\n'+r.read_text()+'\n'+c.read_text()+'\n'+page[i:]
page=re.sub(r'https://[^\s\'\")]+\.woff2','data:font/woff2;base64,AA==',page)
page=page.replace('</body>', '''<output id="test"></output><script>
try{
  $('skip').click();prefs.motion=false;apply();$('enter').click();
  if(!$('latest').disabled||!$('random').disabled||$('offline')||$('local')||$('detail'))throw Error('local preview still available');
  show('library');if(!$('links').children.length)throw Error('empty online catalog');show('stories');show('top');show('home');
  let refreshed=0;window.ScipOnline={refresh(){refreshed++},open(url,id){window.testRoute=id+url}};
  $('shuffle').click();if(refreshed!==1||!$('shuffle').disabled)throw Error('refresh failed');
  window.__onlineHomeApply(null,null);if(!$('random').disabled||$('shuffle').disabled)throw Error('offline fallback exposed an article');
  const item={online:true,url:'https://scp-wiki-cn.wikidot.com/scp-173',title:'在线测试',excerpt:'验证卡片'};
  window.__onlineHomeApply(item,item);$('random').click();if($('random').disabled||window.testRoute!=='random'+item.url)throw Error('online card failed');
  $('command-input').value='READ CN-002';$('command-form').dispatchEvent(new Event('submit',{cancelable:true}));if(window.testRoute!=='scp-cn-002')throw Error('command route failed');
  $('test').textContent='PASS online-only archive navigation';
}catch(e){document.getElementById('test').textContent='FAIL '+e.message;}
</script></body>''')
chrome=next((shutil.which(n) for n in ('google-chrome','chromium','chromium-browser') if shutil.which(n)),None)
assert chrome,'Chrome required'
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'test.html';path.write_text(page,encoding='utf-8')
    result=subprocess.run([chrome,'--headless','--no-sandbox','--disable-gpu','--virtual-time-budget=1500','--dump-dom',path.as_uri()],capture_output=True,text=True,timeout=45,check=True)
    status=re.search(r'<output id="test">([^<]*)</output>',result.stdout)
    assert status and status.group(1)=='PASS online-only archive navigation',status.group(1) if status else result.stderr[-600:]
print('Chrome: terminal login, online categories, offline placeholder, shuffle, and command route verified')
