from pathlib import Path

g=Path('app/build.gradle')
s=g.read_text(encoding='utf-8')
s=s.replace('versionCode 141','versionCode 142').replace("versionName '0.9.51'","versionName '0.9.52'")
assert 'versionCode 142' in s and "versionName '0.9.52'" in s
g.write_text(s,encoding='utf-8')
