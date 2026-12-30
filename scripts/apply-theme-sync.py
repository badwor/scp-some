from pathlib import Path
import re
import subprocess

p = Path('app/src/main/assets/anomaly-events.js')
s = p.read_text(encoding='utf-8')
def replace(old, new):
    global s
    if new in s or old not in s:
        return
    s = s.replace(old, new, 1)

replace("  }if(effect)play(effect);};\n", "\n")
replace("  const home=document.getElementById('home'), desk=document.getElementById('desk'), main=document.querySelector('main');\n  if(!home||!desk||!main||document.getElementById('anomaly-lab'))return;", "  if(window.__scipAnomalyTest)return;\n  const main=document.querySelector('main')||document.body, home=document.getElementById('home')||main, desk=document.body;\n  if(!main)return;")
if '  if(window.__scipAnomalyTest)return;' not in s:s=s.replace("  'use strict';\n", "  'use strict';\n  if(!main)return;\n", 1)
s = re.sub(r"  const lab=.*?  document\.head\.append\(style\);\n", """  const style=document.createElement('style');
  style.textContent=`.anomaly-fx{position:fixed;inset:0;z-index:2147483640;pointer-events:none;overflow:hidden}.anomaly-recovery{position:absolute;inset:0;display:grid;place-items:center;background:#000;color:var(--ink,#9ef2c6);font:12px/1.8 monospace;padding:24px}.anomaly-toast{position:fixed;right:12px;bottom:max(16px,env(safe-area-inset-bottom));z-index:2147483641;width:min(calc(100% - 24px),390px);background:var(--panel,#10231d);border:1px solid var(--edge,#34574a);border-radius:8px;box-shadow:0 6px 24px #0008;overflow:hidden;padding:13px 14px 13px 50px;color:var(--ink,#9ef2c6)}.anomaly-toast button{position:absolute;top:3px;left:3px;width:40px;height:44px;display:grid;place-items:center;padding:0;border:0;background:none;font:20px monospace;color:var(--muted,#9ab4a8)}.anomaly-toast__track{position:absolute;bottom:0;left:0;right:0;height:3px;background:var(--edge,#34574a)}.anomaly-toast__track i{display:block;height:100%;background:var(--ink,#9ef2c6);transform-origin:left center}`;
  document.head.append(style);
""",s,count=1,flags=re.S)
replace("  const motion=()=>!reduced.matches&&document.body.classList.contains('motion');","  const motion=()=>!reduced.matches&&!document.body.classList.contains('no-motion');")
replace("  const blocked=()=>document.hidden||home.hidden||desk.hidden||document.body.classList.contains('alert')||","  const blocked=()=>document.hidden||document.body.classList.contains('alert')||")
replace("  let current=null,closeToast=null;","  let current=null,closeToast=null;\n  const trigger={disabled:false};")
replace("if(typeof record==='function')record('异常效果测试 / '+label)","if(typeof record==='function')record('随机异常事件 / '+label)")
s=re.sub(r"\n\s*trigger\.onclick=.*?\n","\n",s,count=1)
insert="""  function scheduleRandom(){clearTimeout(scheduleRandom.timer);scheduleRandom.timer=setTimeout(()=>{if(!blocked()&&!current)play(effects[Math.floor(Math.random()*effects.length)]);scheduleRandom();},240000+Math.floor(Math.random()*120000));}
  scheduleRandom();
"""
needle="  document.addEventListener('visibilitychange',()=>{if(document.hidden){cancel();dismissToast();}});\n"
if insert not in s:s=s.replace(needle,insert+needle,1)
if 'window.__scipAnomalyTest={play,effects' not in s:s=s.replace("})();\n","  window.__scipAnomalyTest={play,effects,stop:()=>clearTimeout(scheduleRandom.timer)};\n})();\n",1)
p.write_text(s,encoding='utf-8')

g=Path('app/build.gradle');gs=g.read_text(encoding='utf-8').replace('versionCode 153\n','versionCode 154\n').replace("versionName '0.9.63'","versionName '0.9.64'")
assert 'versionCode 154\n' in gs and "versionName '0.9.64'" in gs
g.write_text(gs,encoding='utf-8')
