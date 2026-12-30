from pathlib import Path
import subprocess
p=Path('app/src/main/assets/anomaly-events.js')
subprocess.run(['node','--check',str(p)],check=True)
subprocess.run(['python3','scripts/check-anomaly-browser.py'],check=True)
g=Path('app/build.gradle');s=g.read_text(encoding='utf-8')
s=s.replace('versionCode 155\n','versionCode 156\n').replace("versionName '0.9.65'","versionName '0.9.66'")
assert 'versionCode 156\n' in s and "versionName '0.9.66'" in s
g.write_text(s,encoding='utf-8')
