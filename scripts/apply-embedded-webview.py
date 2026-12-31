from pathlib import Path
import re
import runpy

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
anchor='s.setJavaScriptCanOpenWindowsAutomatically(false);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
        s.setSupportZoom(false);s.setBuiltInZoomControls(false);s.setDisplayZoomControls(false);
        s.setSupportMultipleWindows(false);
        w.setHorizontalScrollBarEnabled(false);w.setVerticalScrollBarEnabled(false);
        w.setOverScrollMode(View.OVER_SCROLL_NEVER);''',1)
assert 'WebView terminal,article,catalog;' in s and 'setupReader()' not in s
p.write_text(s,encoding='utf-8')

# Keep the legacy prepareTerminal splice marker, but never show the shortcut.
p=Path('index.html');s=p.read_text(encoding='utf-8')
s,n=re.subn(r'(<button\s+id="wikiHome")',r'\1 hidden',s,count=1)
assert n==1 and "$('wikiHome').onclick" in s
p.write_text(s,encoding='utf-8')
p=Path('app/src/main/assets/reading-rooms.js')
with p.open('a',encoding='utf-8') as f:f.write("\n;document.getElementById('wikiHome')?.remove();\n")

manifest=Path('app/src/main/AndroidManifest.xml').read_text(encoding='utf-8')
assert manifest.count('android:screenOrientation="portrait"')==3
p=Path('scripts/check-room-directory.py');s=p.read_text(encoding='utf-8')
mark=" $('room-regression').textContent='PASS';"
assert s.count(mark)==1
p.write_text(s.replace(mark," ok(!$('wikiHome'),'external browser shortcut still present');\n"+mark,1),encoding='utf-8')

runpy.run_path(str(Path(__file__).with_name('apply-reader-compat.py')),run_name='__main__')
