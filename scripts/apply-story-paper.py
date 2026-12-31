from pathlib import Path

def edit(p,a,b):
    s=p.read_text();assert s.count(a)==1,(p,a);p.write_text(s.replace(a,b,1))

g=Path('app/build.gradle')
edit(g,'versionCode 176','versionCode 177')
edit(g,"versionName '0.9.86'","versionName '0.9.87'")
assets=Path('app/src/main/assets');r=assets/'reading-rooms.js'
edit(r,'const [slug,title,score] of entries.slice(shown,shown+40)','const [slug,title,score,desc] of entries.slice(shown,shown+40)')
edit(r,'()=>openWiki(slug,title)));',"()=>{if((id==='stories'||key==='top-tale')&&window.ScipOnline?.openStory)window.ScipOnline.openStory(slug,title,desc||'');else openWiki(slug,title);}));")
with r.open('a') as f:f.write('\n'+(assets/'story-paper.js').read_text())
b=Path('scripts/bundle-room-catalog.py')
edit(b,'        rows.setdefault(slug,[slug,title[:240],score])','''        entry=[slug,title[:240],score]
        if kind!='rank':
            parent=a.find_parent(['li','p','dt','td'])
            if parent and not (parent.name=='li' and parent.find(['ul','ol'])):
                text=parent.get_text(' ',strip=True)
                desc=text[len(title):].strip(' —–·:：|') if text.startswith(title) else ''
                if not desc and parent.name in ('dt','td'):
                    node=parent.find_next_sibling()
                    if node and node.name in ('dd','td'):desc=node.get_text(' ',strip=True)
                if len(desc)>=12 and not desc.startswith(('作者','译者','翻译：')):
                    entry.append(re.split(r'(?<=[。！？])',desc,maxsplit=1)[0][:200])
        rows.setdefault(slug,entry)''')
edit(b,"snapshot['top-month']=[]",'''descriptions={row[0]:row[3] for key in ('translated','cn-original','featured') for row in snapshot[key] if len(row)>3}
for row in snapshot['top-tale']:
    if row[0] in descriptions:row.append(descriptions[row[0]])
snapshot['top-month']=[]''')
p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p,'    final class HomeOnlineBridge {','''    private boolean storyPaper, storyReady, storyFading;
    private String storyTitle;
    final class HomeOnlineBridge {
        @JavascriptInterface public void openStory(String slug,String title,String desc){
            if(slug==null||!slug.matches("[a-z0-9][a-z0-9-]{0,99}"))return;
            runOnUiThread(()->{
                if(isDestroyed()||!homePageReady||terminal.getVisibility()!=View.VISIBLE||extracting)return;
                openReaderInternal("https://"+HOST+"/"+slug,false,briefStory(title),briefStory(desc));
            });
        }
        @JavascriptInterface public void storyPaperDone(int token){runOnUiThread(()->revealStory(token));}
''')
edit(p,'''    void openReader(String url,boolean catalogSource){
        if(url==null||!official(Uri.parse(url))||isDestroyed())return;
        cancelArticle();session++;lastUrl=url;fromCatalog=catalogSource;
        show(fromCatalog?catalog:terminal);startMotion(url);extracting=true;
        message("正在后台抓取并重排正文…");
        final int token=request;''','''    void openReader(String url,boolean catalogSource){openReaderInternal(url,catalogSource,null,null);}
    private static String briefStory(String text){return text==null?"":text.substring(0,Math.min(text.length(),240));}
    private void openReaderInternal(String url,boolean catalogSource,String title,String desc){
        if(url==null||!official(Uri.parse(url))||isDestroyed())return;
        cancelArticle();session++;lastUrl=url;fromCatalog=catalogSource;
        show(fromCatalog?catalog:terminal);extracting=true;final int token=request;
        storyPaper=title!=null&&!catalogSource&&android.animation.ValueAnimator.areAnimatorsEnabled();
        if(storyPaper){
            stopMotion();message("");storyTitle=title;
            terminal.evaluateJavascript("window.__storyPaperStart?.("+token+","+JSONObject.quote(title)+","+JSONObject.quote(desc)+")===true",v->{
                if(token!=request||!extracting||isDestroyed())return;
                if(!"true".equals(v)&&!storyReady){storyPaper=false;message("正在后台抓取并重排正文…");}
            });
        }else{startMotion(url);message("正在后台抓取并重排正文…");}''')
edit(p,'                lock.loading(95);article.loadUrl(articleUrl);','''                if(storyPaper){storyTitle=data.optString("title",storyTitle);article.setVisibility(View.INVISIBLE);}
                else lock.loading(95);
                article.loadUrl(articleUrl);''')
edit(p,'            if(extracting&&url.equals(articleUrl)){','''            if(extracting&&url.equals(articleUrl)){
                if(storyPaper){
                    final int token=request;
                    article.postVisualStateCallback(token,new WebView.VisualStateCallback(){
                        @Override public void onComplete(long id){readyStory(token);}
                    });
                    area.postDelayed(()->readyStory(token),650);
                    return;
                }''')
edit(p,'    void cancelArticle(){request++;extracting=false;articleUrl=null;local=null;article.stopLoading();article.setVisibility(View.GONE);}','''    private void readyStory(int token){
        if(token!=request||!extracting||isDestroyed()||!storyPaper||storyReady)return;
        storyReady=true;
        terminal.evaluateJavascript("window.__storyPaperReady?.("+token+","+JSONObject.quote(storyTitle)+")===true",v->{if(!"true".equals(v))revealStory(token);});
        area.postDelayed(()->revealStory(token),2500);
    }
    private void revealStory(int token){
        if(token!=request||!extracting||isDestroyed()||!storyReady||storyFading)return;
        storyFading=true;message("");article.setAlpha(0f);article.setVisibility(View.VISIBLE);
        syncTheme();applyReaderSettings();
        article.animate().alpha(1f).setDuration(220).withEndAction(()->finishStory(token)).start();
        area.postDelayed(()->finishStory(token),460);
    }
    private void finishStory(int token){
        if(token!=request||isDestroyed()||!storyFading)return;
        storyPaper=false;storyReady=false;storyFading=false;extracting=false;article.setAlpha(1f);show(article);
        terminal.evaluateJavascript("window.__storyPaperClose?.()",null);
    }
    void cancelArticle(){
        request++;extracting=false;articleUrl=null;local=null;
        if(storyPaper||storyReady||storyFading)terminal.evaluateJavascript("window.__storyPaperClose?.()",null);
        storyPaper=false;storyReady=false;storyFading=false;article.animate().cancel();article.setAlpha(1f);
        article.stopLoading();article.setVisibility(View.GONE);
    }''')
