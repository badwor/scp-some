from pathlib import Path
import subprocess
p=Path('app/src/main/assets/anomaly-events.js')
subprocess.run(['node','--check',str(p)],check=True)
subprocess.run(['python3','scripts/check-anomaly-browser.py'],check=True)
g=Path('app/build.gradle');s=g.read_text(encoding='utf-8')
s=s.replace('versionCode 156\n','versionCode 161\n').replace('versionCode 158\n','versionCode 161\n').replace('versionCode 159\n','versionCode 161\n').replace('versionCode 160\n','versionCode 161\n').replace("versionName '0.9.66'","versionName '0.9.71'").replace("versionName '0.9.68'","versionName '0.9.71'").replace("versionName '0.9.69'","versionName '0.9.71'").replace("versionName '0.9.70'","versionName '0.9.71'")
assert 'versionCode 161\n' in s and "versionName '0.9.71'" in s
g.write_text(s,encoding='utf-8')
