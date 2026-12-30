from pathlib import Path

g = Path('app/build.gradle')
s = g.read_text(encoding='utf-8')
s=s.replace('versionCode 136','versionCode 137').replace("versionName '0.9.46'","versionName '0.9.47'")
assert 'versionCode 137' in s and "versionName '0.9.47'" in s
g.write_text(s,encoding='utf-8')
