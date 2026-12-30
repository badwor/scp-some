from pathlib import Path
import subprocess

p = Path('app/build.gradle')
s = p.read_text(encoding='utf-8')
s = s.replace('versionCode 146\n', 'versionCode 147\n').replace("versionName '0.9.56'", "versionName '0.9.57'")
assert 'versionCode 147\n' in s and "versionName '0.9.57'" in s
if 'inputs.file anomalyEvents' not in s or "+anomalyEvents.getText('UTF-8')+" not in s:
    raise SystemExit('Anomaly effect script is not wired into the app')
subprocess.run(['node', '--check', 'app/src/main/assets/anomaly-events.js'], check=True)
p.write_text(s, encoding='utf-8')
