from pathlib import Path

g = Path('app/build.gradle')
s = g.read_text(encoding='utf-8')
for previous in (134, 135):
    s = s.replace(f'versionCode {previous}', 'versionCode 136').replace(f"versionName '0.9.{previous-90}'", "versionName '0.9.46'")
assert 'versionCode 136' in s and "versionName '0.9.46'" in s
g.write_text(s, encoding='utf-8')
