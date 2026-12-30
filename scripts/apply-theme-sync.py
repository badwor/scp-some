from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
sig='    boolean terminalNavigation(WebView w,WebResourceRequest r){'
positions=[]; start=0
while True:
    i=s.find(sig,start)
    if i<0: break
    positions.append(i); start=i+len(sig)
for i in reversed(positions[1:]):
    brace=s.find('{',i); depth=0; end=None
    for j in range(brace,len(s)):
        if s[j]=='{': depth+=1
        elif s[j]=='}':
            depth-=1
            if depth==0:
                end=j+1
                while end<len(s) and s[end] in ' \\t\\r\\n': end+=1
                break
    if end is None: raise SystemExit('Unbalanced terminalNavigation method')
    s=s[:i]+s[end:]
main.write_text(s)
# The native shell was initially kept invisible while assembling its views. Reveal it
# before placing the original-style boot progress layer over it.
p=root/'app/src/main/java/cn/badwor/scip/NativeHomeActivity.java'
t=p.read_text()
needle='    private void showBoot(){\n        overlay=new FrameLayout(this);'
if needle in t:t=t.replace(needle,'    private void showBoot(){\n        root.setVisibility(View.VISIBLE);\n        overlay=new FrameLayout(this);',1)
p.write_text(t)
