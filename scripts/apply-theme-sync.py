from pathlib import Path
p=Path('app/build.gradle')
s=p.read_text(encoding='utf-8')
for n in range(143,146):
    s=s.replace(f'versionCode {n}', 'versionCode 145')
for minor in range(52,56):
    s=s.replace(f"versionName '0.9.{minor}'", "versionName '0.9.55'")
if 'versionCode 145' not in s or "versionName '0.9.55'" not in s:
    raise SystemExit('Could not set anomaly release version')
p.write_text(s,encoding='utf-8')
