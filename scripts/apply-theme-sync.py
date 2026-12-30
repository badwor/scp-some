from pathlib import Path
import subprocess

p = Path('app/build.gradle')
s = p.read_text(encoding='utf-8')
s = s.replace('versionCode 145\n', 'versionCode 146\n').replace("versionName '0.9.55'", "versionName '0.9.56'")
assert 'versionCode 146\n' in s and "versionName '0.9.56'" in s
if 'inputs.file anomalyEvents' not in s or "+anomalyEvents.getText('UTF-8')+" not in s:
    raise SystemExit('Anomaly effect script is not wired into the app')
subprocess.run(['node', '--check', 'app/src/main/assets/anomaly-events.js'], check=True)
p.write_text(s, encoding='utf-8')
