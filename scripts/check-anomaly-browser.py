"""Exercise actual page text geometry and timers, not a mock DOM."""
from pathlib import Path
import shutil
import subprocess
import tempfile

chrome = next((p for name in ('google-chrome', 'chromium', 'chromium-browser') if (p := shutil.which(name))), None)
assert chrome, 'Chrome is required for the anomaly browser test'
source = Path('app/src/main/assets/anomaly-events.js').read_text(encoding='utf-8')
fixture = '''<!doctype html><meta charset="utf-8"><style>[hidden]{display:none!important}#outside{margin-top:1200px}</style>
<body class="motion"><main><div id="desk"><section id="home"><section id="site-map">站点地图</section><p id="outside">不可见标题</p></section></div></main>
<output id="test"></output><script>
window.onerror=(message)=>{document.getElementById('test').textContent='ERROR: '+message;};
</script><script>''' + source + '''</script><script>
const title=document.querySelector('#anomaly-lab h3'), original=title.textContent;
const select=document.querySelector('#anomaly-lab select'), button=document.querySelector('#anomaly-lab button');
const result=document.getElementById('test');
let initial, partial, untouched, noEarlyNotice;
select.value='scramble';button.click();
setTimeout(()=>{initial=title.textContent!==original&&title.textContent.includes('▓');untouched=document.getElementById('outside').textContent==='不可见标题';noEarlyNotice=!document.querySelector('.anomaly-toast');},225);
setTimeout(()=>{partial=title.textContent.startsWith('异常效')&&title.textContent!==original;},950);
setTimeout(()=>{
  const notice=document.querySelector('.anomaly-toast');
  if(!initial||!partial||!untouched||!noEarlyNotice||title.textContent!==original||button.disabled||!notice){result.textContent='FAIL: '+JSON.stringify({initial,partial,untouched,noEarlyNotice,restored:title.textContent===original,disabled:button.disabled,notice:!!notice});return;}
  notice.querySelector('button').click();
  if(document.querySelector('.anomaly-toast')){result.textContent='FAIL: close button';return;}
  select.value='offset';button.click();
  setTimeout(()=>{initial=title.textContent!==original;},225);
  setTimeout(()=>{result.textContent=initial&&title.textContent===original&&!button.disabled&&document.querySelector('.anomaly-toast')?'PASS ANOMALY BROWSER':'FAIL: offset';},1350);
},1650);
</script>'''
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / 'test.html'
    page.write_text(fixture, encoding='utf-8')
    run = subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-gpu', '--no-first-run', '--disable-background-timer-throttling', '--window-size=480,800', '--virtual-time-budget=3600', '--dump-dom', '--user-data-dir='+str(Path(tmp)/'profile'), page.as_uri()], capture_output=True, text=True, timeout=45, check=True)
    start = run.stdout.find('<output id="test">')
    result = run.stdout[start:run.stdout.find('</output>', start)] if start >= 0 else 'No browser output'
    assert result == '<output id="test">PASS ANOMALY BROWSER', result
    print('Chrome: both text effects animate and restore; notification timing and close confirmed')
