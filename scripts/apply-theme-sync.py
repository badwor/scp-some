from pathlib import Path

g=Path('app/build.gradle')
s=g.read_text(encoding='utf-8')
s=s.replace('versionCode 134','versionCode 135').replace("versionName '0.9.44'","versionName '0.9.45'")
assert 'versionCode 135' in s and "versionName '0.9.45'" in s
g.write_text(s,encoding='utf-8')
