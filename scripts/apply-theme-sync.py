from pathlib import Path

g = Path('app/build.gradle')
s = g.read_text(encoding='utf-8')
s=s.replace('versionCode 137','versionCode 138').replace("versionName '0.9.47'","versionName '0.9.48'")
assert 'versionCode 138' in s and "versionName '0.9.48'" in s
g.write_text(s,encoding='utf-8')
