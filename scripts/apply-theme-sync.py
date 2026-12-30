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
    depth=0; end=None
    for j in range(s.find('{',i),len(s)):
        if s[j]=='{': depth+=1
        elif s[j]=='}':
            depth-=1
            if depth==0:
                end=j+1
                while end<len(s) and s[end] in ' \t\r\n': end+=1
                break
    if end is None: raise SystemExit('Unbalanced terminalNavigation method')
    s=s[:i]+s[end:]
main.write_text(s)
# Keep a monotonic release number; original packaged terminal remains the launcher for exact layout and animations.
g=root/'app/build.gradle'; t=g.read_text().replace('versionCode 121','versionCode 122').replace("versionName '0.9.31'","versionName '0.9.32'"); g.write_text(t)
