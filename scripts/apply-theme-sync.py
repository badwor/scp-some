from pathlib import Path

g=Path('app/build.gradle')
s=g.read_text(encoding='utf-8')
s=s.replace('versionCode 133','versionCode 134').replace("versionName '0.9.43'","versionName '0.9.44'")
assert 'versionCode 134' in s and "versionName '0.9.44'" in s
g.write_text(s,encoding='utf-8')
