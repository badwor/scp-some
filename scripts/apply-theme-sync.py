from pathlib import Path

g=Path('app/build.gradle')
s=g.read_text(encoding='utf-8')
s=s.replace('versionCode 132','versionCode 133').replace("versionName '0.9.42'","versionName '0.9.43'")
assert 'versionCode 133' in s and "versionName '0.9.43'" in s
g.write_text(s,encoding='utf-8')
