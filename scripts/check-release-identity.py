"""Cross-check build metadata and Android identity against the signed APK."""
from pathlib import Path
import json
import re
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
meta = json.loads((root/'release.json').read_text(encoding='utf-8'))
apk, aapt = sys.argv[1:]
with zipfile.ZipFile(apk) as archive:
    assert json.loads(archive.read('assets/release-info.json')) == meta, 'wrong packaged release metadata'
    assert 'assets/reader-mode.js' not in archive.namelist(), 'obsolete browser extractor packaged'
    terminal = archive.read('assets/index.html').decode()
    assert '<title>SCIP-NET · CN-07</title>' in terminal and f"BUILD {meta['versionName']} / APK" in terminal, 'wrong terminal build label'
    assert not re.search(r'id="(?:offline|detail|local|recents)"', terminal), 'local demo UI packaged'
info = subprocess.check_output([aapt,'dump','badging',apk], text=True)
package = re.search(r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'", info, re.M)
assert package and package.groups() == ('cn.badwor.scip.release',str(meta['versionCode']),meta['versionName']), 'wrong signed APK identity'
assert f"application-label:'{meta['name']}'" in info.splitlines(), 'wrong Android display name'
print(f"Verified {meta['name']} {meta['versionName']} ({meta['versionCode']}): manifest, terminal and release metadata agree")
