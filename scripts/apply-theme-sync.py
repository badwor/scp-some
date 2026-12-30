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

p=root/'app/src/main/java/cn/badwor/scip/NativeHomeActivity.java'; t=p.read_text()
if 'import java.util.List;' not in t:t=t.replace('import java.util.Locale;','import java.util.Locale;\nimport java.util.List;')
if 'volumeSource' not in t:t=t.replace('archiveKind="en",selectedVolume="scp-series"','archiveKind="en",volumeSource="en",selectedVolume="scp-series"')
if 'private Button navButton;' not in t:t=t.replace('private LinearLayout main,content,drawerPanel;','private LinearLayout main,content,drawerPanel;private Button navButton;')
old='Button menu=plain("☰",24);menu.setOnClickListener(v->openDrawer());h.addView(menu,new LinearLayout.LayoutParams(dp(44),dp(48)));'
t=t.replace(old,'navButton=plain("☰",24);navButton.setVisibility(View.GONE);navButton.setOnClickListener(v->openDrawer());h.addView(navButton,new LinearLayout.LayoutParams(dp(44),dp(48)));')
t=t.replace('private void showGate(){current="gate";clear();','private void showGate(){current="gate";if(navButton!=null)navButton.setVisibility(View.GONE);clear();')
t=t.replace('private void showHome(boolean code){current="home";clear();','private void showHome(boolean code){current="home";if(navButton!=null)navButton.setVisibility(View.VISIBLE);clear();')
if 'private void clear(){' not in t:
    marker=' private void showBoot(){'
    t=t.replace(marker,' private void clear(){if(content!=null)content.removeAllViews();}\n'+marker,1)
t=t.replace('roomHeader("TALES / 故事阅览室","台灯亮着。档案里没有收容等级，只有留下故事的人。");','roomHeader("TALES / 故事阅览室","台灯亮着。档案里没有收容等级，只有留下故事的人。",null);')
t=t.replace('roomHeader("RATING INDEX / 评分索引","在线榜单以中文维基实时评分为准；离线示例单独列出。\");','roomHeader("RATING INDEX / 评分索引","在线榜单以中文维基实时评分为准；离线示例单独列出。",null);')
t=t.replace('roomHeader("JOKES / 搞笑档案","分类目录取自内置快照；条目正文联网调阅。\");','roomHeader("JOKES / 搞笑档案","分类目录取自内置快照；条目正文联网调阅。",null);')
t=t.replace('back.setOnClickListener(v->showHome(false));content.addView(back);String title=', 'back.setOnClickListener(v->{if("volume".equals(kind))showArchive(volumeSource);else if("en".equals(kind)||"cn".equals(kind))showArchive("library");else showHome(false);});content.addView(back);String title=',1)
t=t.replace('else if("en".equals(kind)||"cn".equals(kind)){archiveKind=kind;int max=', 'else if("en".equals(kind)||"cn".equals(kind)){archiveKind=kind;volumeSource=kind;int max=',1)
sig2=' private void animateRows(ViewGroup g,long start,long step){'
if sig2 in t:
 i=t.index(sig2);brace=t.index('{',i);depth=0
 for j in range(brace,len(t)):
  if t[j]=='{':depth+=1
  elif t[j]=='}':
   depth-=1
   if depth==0:
    t=t[:i]+' private void animateRows(ViewGroup g,long start,long step){if(!motion)return;for(int i=0;i<g.getChildCount();i++){View v=g.getChildAt(i);v.setAlpha(0f);v.animate().alpha(1f).setStartDelay(start+i*step).setDuration(205).setInterpolator(new PathInterpolator(.22f,.61f,.36f,1f)).start();}}'+t[j+1:];break
p.write_text(t)

p=root/'app/src/main/java/cn/badwor/scip/NativeCatalogActivity.java'; t=p.read_text()
t=t.replace('TextView title=label("原站项目 · 中文译文",27,0xffedf1ef);','String heading="cn".equals(kind)?"中文分部 · 原创项目":"joke".equals(kind)?"搞笑 SCP":"ex".equals(kind)?"已解明":"原站项目 · 中文译文";TextView title=label(heading,27,0xffedf1ef);')
p.write_text(t)

p=root/'app/src/main/java/cn/badwor/scip/OnlineActivity.java';t=p.read_text().replace('private static final class Client extends WebViewClient','private static class Client extends WebViewClient');p.write_text(t)

g=root/'app/build.gradle'; t=g.read_text().replace('versionCode 120','versionCode 121').replace("versionName '0.9.30'","versionName '0.9.31'");g.write_text(t)
