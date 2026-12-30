from pathlib import Path

p = Path('app/build.gradle')
s = p.read_text(encoding='utf-8')
s = s.replace('versionCode 143\n', 'versionCode 144\n').replace("versionName '0.9.53'", "versionName '0.9.54'")
assert 'versionCode 144\n' in s and "versionName '0.9.54'" in s
p.write_text(s, encoding='utf-8')
