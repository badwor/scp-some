from pathlib import Path

g=Path('app/build.gradle')
s=g.read_text(encoding='utf-8')
for previous in (130,131):
    s=s.replace(f'versionCode {previous}', 'versionCode 132').replace(f"versionName '0.9.{previous-90}'", "versionName '0.9.42'")
assert 'versionCode 132' in s and "versionName '0.9.42'" in s
g.write_text(s,encoding='utf-8')
