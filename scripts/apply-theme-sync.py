from pathlib import Path
import re
import subprocess
p=Path('app/src/main/assets/anomaly-events.js')
subprocess.run(['node','--check',str(p)],check=True)
subprocess.run(['python3','scripts/check-anomaly-browser.py'],check=True)
g=Path('app/build.gradle');s=g.read_text(encoding='utf-8')
s=re.sub(r'versionCode \d+', 'versionCode 163', s, count=1)
s=re.sub(r"versionName '[^']+'", "versionName '0.9.73'", s, count=1)
assert 'versionCode 163\n' in s and "versionName '0.9.73'" in s
g.write_text(s,encoding='utf-8')
