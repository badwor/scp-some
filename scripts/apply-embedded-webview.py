from pathlib import Path
import re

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

# Remove the site-home shortcut without changing in-app archive navigation or attribution links.
p=Path('index.html');s=p.read_text(encoding='utf-8')
s,n=re.subn(r'<button\b[^>]*\bid="wikiHome"[^>]*>.*?</button>','',s,count=1,flags=re.S)
assert n==1
s,k=re.subn(r"\$\('wikiHome'\)\.onclick\s*=", "(document.getElementById('wikiHome')||{}).onclick=",s,count=1)
assert k==1
p.write_text(s,encoding='utf-8')
