from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STAGES = (
    ('terminal and reader', ('theme-sync', 'reader-enhancements', 'home-online', 'native-reader')),
    ('terminal motion', ('card-interruptions', 'motion-polish', 'room-reveal', 'home-random')),
    ('directories', ('room-card-motion', 'room-animation-fix', 'room-return-fix', 'room-list-polish', 'room-directory-layout', 'room-directory-content', 'room-directory-freeze', 'room-hierarchy')),
    ('story, lore and compatibility', ('story-paper', 'story-catalog-notes', 'reader-components')),
    ('article diagnostics', ('article-diagnostics',)),
    ('release information', ('update-panel',)),
    ('directory cache', ('directory-cache',)),
    ('settings', ('settings-options',)),
    ('my archives', ('my-archives',)),
    ('operation log', ('operation-log',)),
    ('log monitor', ('log-monitor',)),
    ('global effects', ('global-effects',)),
    ('global search', ('global-search',)),
    ('page cache', ('page-cache',)),
    ('reader resource cache', ('reader-resource-cache',)),
    ('reader find', ('reader-find',)),
    ('visual redesign', ('visual-redesign',)),
    ('terminal bar motion', ('terminal-bar-motion',)),
)

native_patch=ROOT/'scripts/apply-native-reader.py'
patch_text=native_patch.read_text(encoding='utf-8')
fixed_patch=patch_text.replace(chr(92)*2,chr(92))
if fixed_patch!=patch_text:
    native_patch.write_text(fixed_patch,encoding='utf-8')

def replace(path, pattern, replacement):
    text=path.read_text(encoding='utf-8')
    text,n=re.subn(pattern,lambda _:replacement,text,flags=re.M)
    if n!=1:raise ValueError(f'{path}: expected one anchor {pattern!r}, found {n}')
    path.write_text(text,encoding='utf-8')

for label,names in STAGES:
    print(f'::group::Prepare {label}',flush=True)
    try:
        for name in names:subprocess.run(['python3',f'scripts/apply-{name}.py'],cwd=ROOT,check=True)
    finally:print('::endgroup::',flush=True)

subprocess.run(['node','scripts/check-directory-cache.cjs'],cwd=ROOT,check=True)
subprocess.run(['node','scripts/check-home-selection.cjs'],cwd=ROOT,check=True)
subprocess.run(['node','scripts/check-my-archives.cjs'],cwd=ROOT,check=True)
subprocess.run(['node','scripts/check-log-monitor.cjs'],cwd=ROOT,check=True)
subprocess.run(['node','scripts/check-global-effects.cjs'],cwd=ROOT,check=True)
subprocess.run(['node','scripts/check-global-search.cjs'],cwd=ROOT,check=True)
subprocess.run(['python3','scripts/check-visual-redesign.py'],cwd=ROOT,check=True)
subprocess.run(['node','scripts/check-site-incidents.cjs'],cwd=ROOT,check=True)
subprocess.run(['node','scripts/check-lore-cod.cjs'],cwd=ROOT,check=True)
subprocess.run(['python3','scripts/check-article-fetch.py'],cwd=ROOT,check=True)
meta=json.loads((ROOT/'release.json').read_text(encoding='utf-8'))
code,version,name=meta['versionCode'],meta['versionName'],meta['name']
if type(code)is not int or not 0<code<=2100000000 or not re.fullmatch(r'[0-9]+[.][0-9]+[.][0-9]+',version) or name!='SCIP-NET':raise ValueError('Invalid SCIP-NET release metadata')
gradle=ROOT/'app/build.gradle'
replace(gradle,r'^        versionCode [0-9]+$',f'        versionCode {code}')
replace(gradle,r"^        versionName '[^']+'$",f"        versionName '{version}'")
replace(ROOT/'app/src/main/AndroidManifest.xml',r'(<application )android:label="[^"]+"',f'<application android:label="{name}"')
replace(ROOT/'index.html',r'<title>[^<]+</title>',f'<title>{name} · CN-07</title>')
assets=ROOT/'app/src/main/assets'
for source in (ROOT/'app/src/main/java').rglob('*.java'):
    if 'reader-mode.js' in source.read_text(encoding='utf-8'):raise ValueError(f'Legacy extractor still referenced by {source}')
(assets/'reader-mode.js').unlink(missing_ok=True)
(assets/'release-info.json').write_text(json.dumps(meta,ensure_ascii=False,sort_keys=True)+chr(10),encoding='utf-8')
