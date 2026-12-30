"""Exercise timed anomaly playback and generic-page text restoration."""
from pathlib import Path
import shutil
import subprocess
import tempfile

chrome = next((p for name in ('google-chrome', 'chromium', 'chromium-browser') if (p := shutil.which(name))), None)
assert chrome, 'Chrome is required for the anomaly browser test'
source = Path('app/src/main/assets/anomaly-events.js').read_text(encoding='utf-8')
source = source.replace('240000+Math.floor(Math.random()*120000)', '20').replace('Math.floor(Math.random()*effects.length)', '0')
fixture = '''<!doctype html><meta charset="utf-8"><style>[hidden]{display:none!important}</style>
<body class="motion"><main><header>项目档案列表</header><article><h2 id="title">异常效果测试区外的正文</h2><p>项目正文与列表都可以被异常事件覆盖。</p></article></main>
<output id="test"></output><script>window.onerror=(message)=>{document.getElementById('test').textContent='ERROR: '+message;};</script><script>''' + source + '''</script><script>
const result=document.getElementById('test'), title=document.getElementById('title'), original=title.textContent;
setTimeout(()=>{
  const toast=document.querySelector('.anomaly-toast');
  if(!toast||document.getElementById('anomaly-lab')){result.textContent='FAIL: timed event or test panel';return;}
  toast.querySelector('button').click();
  window.__scipAnomalyTest.stop();
  window.__scipAnomalyTest.play(window.__scipAnomalyTest.effects.find(x=>x[0]==='scramble'));
  setTimeout(()=>{
    const active=title.textContent!==original;
    setTimeout(()=>{const restored=title.textContent===original;result.textContent=active&&restored&&!document.querySelector('.anomaly-toast')?'PASS TIMER + SCRAMBLE RESTORE':'FAIL: '+JSON.stringify({active,restored,text:title.textContent});},1400);
  },225);
},900);
</script>'''
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / 'test.html'
    page.write_text(fixture, encoding='utf-8')
    run = subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-gpu', '--no-first-run', '--disable-background-timer-throttling', '--window-size=480,800', '--virtual-time-budget=2700', '--dump-dom', '--user-data-dir='+str(Path(tmp)/'profile'), page.as_uri()], capture_output=True, text=True, timeout=45, check=True)
    start = run.stdout.find('<output id="test">')
    result = run.stdout[start:run.stdout.find('</output>', start)] if start >= 0 else 'No browser output'
    assert result == '<output id="test">PASS TIMER + SCRAMBLE RESTORE', result
    print('Chrome: timed random event, generic-page scramble, full restoration and notification close confirmed')
