from pathlib import Path
import re
import subprocess

p=Path('app/src/main/assets/anomaly-events.js');s=p.read_text(encoding='utf-8')
subprocess.run(['node','--check',str(p)],check=True)
subprocess.run(['python3','scripts/check-anomaly-browser.py'],check=True)
g=Path('app/build.gradle');gs=g.read_text(encoding='utf-8')
gs=gs.replace('versionCode 154\n','versionCode 155\n').replace("versionName '0.9.64'","versionName '0.9.65'")
assert 'versionCode 155\n' in gs and "versionName '0.9.65'" in gs
g.write_text(gs,encoding='utf-8')
