from pathlib import Path

g = Path('app/build.gradle')
s = g.read_text(encoding='utf-8')
s = s.replace('versionCode 137\n', 'versionCode 138\n').replace("versionName '0.9.47'", "versionName '0.9.48'")
assert 'versionCode 138\n' in s and "versionName '0.9.48'" in s
g.write_text(s, encoding='utf-8')
