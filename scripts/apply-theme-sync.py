from pathlib import Path
p=Path('app/build.gradle')
s=p.read_text(encoding='utf-8')
if 'versionCode 143' not in s:
    for n in range(138,143):
        s=s.replace(f'versionCode {n}', 'versionCode 143')
    for minor in range(48,53):
        s=s.replace(f"versionName '0.9.{minor}'", "versionName '0.9.53'")
if 'versionCode 143' not in s or "versionName '0.9.53'" not in s:
    raise SystemExit('Could not set map release version')
p.write_text(s,encoding='utf-8')
