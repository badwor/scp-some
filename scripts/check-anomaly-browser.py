"""Exercise a timed anomaly and text restoration on a generic app page."""
from pathlib import Path
import shutil
import subprocess
import tempfile

chrome = next((p for name in ('google-chrome', 'chromium', 'chromium-browser') if (p := shutil.which(name))), None)
assert chrome, 'Chrome is required for the anomaly browser test'
source = Path('app/src/main/assets/anomaly-events.js').read_text(encoding='utf-8')
source = source.replace('240000+Math.floor(Math.random()*120000)', '20').replace('Math.floor(Math.random()*effects.length)', 'effects.length-1')
fixture = '''<!doctype html><meta charset="utf-8"><style>[hidden]{display:none!important}</style>
<body><main><header>项目档案列表</header><article><h2 id="title">异常效果测试区外的正文</h2><p>项目正文与列表都可以被异常事件覆盖。</p></article></main>
<output id="test"></output><script>window.onerror=(message)=>{document.getElementById('test').textContent='ERROR: '+message;};</script><script>''' + source + '''</script><script>
const result=document.getElementById('test'), title=document.getElementById('title'), original=title.textContent;
window.__scipAnomalyTest.stop();
const testEffects=window.__scipAnomalyTest.effects.map(e=>e[0]==='scramble'?[e[0],e[1],e[2],e[3],true]:[e[0],e[1],e[2],e[3],false]);
window.__scipAnomalyTest.play(testEffects.find(x=>x[0]==='scramble'));
setTimeout(()=>{
  const active=title.textContent!==original;
  const restored=title.textContent===original;
  result.textContent=active&&restored?'PASS RANDOM TIMER + SCRAMBLE RESTORE':'FAIL: '+JSON.stringify({active,restored,text:title.textContent});
},1550);
</script>'''
# start the actual delayed scheduler after the deterministic text test begins
fixture = fixture.replace("window.__scipAnomalyTest.stop();\nconst testEffects", "window.__scipAnomalyTest.stop();\nconst testEffects")
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / 'test.html'
    page.write_text(fixture, encoding='utf-8')
    run = subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-gpu', '--no-first-run', '--disable-background-timer-throttling', '--window-size=480,800', '--virtual-time-budget=2000', '--dump-dom', '--user-data-dir='+str(Path(tmp)/'profile'), page.as_uri()], capture_output=True, text=True, timeout=45, check=True)
    start = run.stdout.find('<output id="test">')
    result = run.stdout[start:run.stdout.find('</output>', start)] if start >= 0 else 'No browser output'
    assert result == '<output id="test">PASS RANDOM TIMER + SCRAMBLE RESTORE', result
    print('Chrome: timed scheduler, generic-page text scramble and full restoration confirmed')
