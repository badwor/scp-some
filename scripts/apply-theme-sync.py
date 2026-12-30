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
p=root/'app/src/main/java/cn/badwor/scip/NativeHomeActivity.java'
t=p.read_text()
t=t.replace('private LinearLayout main,content,drawerPanel;','private LinearLayout main,content,drawerPanel;\n    private Button navButton;')
t=t.replace('Button nav=plain("☰",24);nav.setContentDescription("打开侧边栏");nav.setOnClickListener(v->openDrawer());header.addView(nav,new LinearLayout.LayoutParams(dp(44),dp(48)));','navButton=plain("☰",24);navButton.setContentDescription("打开侧边栏");navButton.setVisibility(View.GONE);navButton.setOnClickListener(v->openDrawer());header.addView(navButton,new LinearLayout.LayoutParams(dp(44),dp(48)));')
t=t.replace('Logo logo=new Logo();LinearLayout.LayoutParams lp=', 'android.widget.ImageView logo=new android.widget.ImageView(this);logo.setImageResource(R.drawable.emblem);logo.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);LinearLayout.LayoutParams lp=')
t=t.replace('Logo small=new Logo();LinearLayout.LayoutParams sp=', 'android.widget.ImageView small=new android.widget.ImageView(this);small.setImageResource(R.drawable.emblem);small.setBackgroundColor(0x00000000);small.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);LinearLayout.LayoutParams sp=')
t=t.replace('enter.setOnClickListener(v->{entered=true;showHome(true);});','enter.setOnClickListener(v->{entered=true;if(navButton!=null)navButton.setVisibility(View.VISIBLE);showHome(true);});')
t=t.replace('private void showGate(){current="gate";clear();','private void showGate(){current="gate";if(navButton!=null)navButton.setVisibility(View.GONE);clear();')
p.write_text(t)
