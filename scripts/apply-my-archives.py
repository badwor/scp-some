from pathlib import Path


def edit(path, old, new):
    s = path.read_text(encoding='utf-8')
    assert s.count(old) == 1, (path, old)
    path.write_text(s.replace(old, new, 1), encoding='utf-8')

h = Path('index.html')
edit(h, 'splash=home||profile||settings||about,', "archives=kind==='my-archives',splash=home||profile||settings||about||archives,")
edit(h, "about?'ABOUT-SCP':'SCP CODE'", "about?'ABOUT-SCP':archives?'MY ARCHIVES':'SCP CODE'")
edit(h, "if(settings)$('caption').textContent='终端设置 / CONFIGURATION';", "if(settings)$('caption').textContent='终端设置 / CONFIGURATION';\n if(archives)$('caption').textContent='我的档案 / LOCAL RECORDS';")
edit(h, 'if(reveal&&!profile&&!settings&&!about)printRows', "if(reveal&&archives&&!$('my-archives').hidden)printRows($('my-archives'),34);if(reveal&&!profile&&!settings&&!about&&!archives)printRows")
edit(h, " }else if(room){", """ }else if(root===$('my-archives')){
  for(const n of root.querySelectorAll('.back,#archive-heading,.archive-tabs,#archive-status,#archive-items > button')){
   const b=n.getBoundingClientRect();if(b.height&&b.top<=innerHeight+40&&b.bottom>=0)groups.push(n);
  }
 }else if(room){""")
edit(h, '<button data-page="logs">', '<button data-page="my-archives">我的档案</button><button data-page="logs">')
edit(h, '<section class="page" id="logs" hidden>', '''<section class="page" id="my-archives" hidden aria-labelledby="archive-heading">
<button class="plain back" type="button">← 返回首页</button>
<h2 id="archive-heading">我的档案</h2>
<div class="archive-tabs" role="group" aria-label="档案分类">
<button type="button" data-archive-kind="recent">继续阅读</button><button type="button" data-archive-kind="favorite">收藏</button><button type="button" data-archive-kind="bookmark">书签</button>
</div><p><small id="archive-status" role="status"></small></p><div id="archive-items"></div>
</section><section class="page" id="logs" hidden>''')
edit(h, '</head>', '''<style>
.archive-tabs{display:flex;flex-wrap:wrap;gap:6px}.archive-tabs button{width:auto;flex:1;padding:8px;text-align:center;white-space:nowrap}.archive-tabs button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
#archive-items{display:grid;gap:8px;padding-bottom:24px}#archive-items button{border-inline-start:3px solid var(--ink);background:var(--panel);overflow-wrap:anywhere}#archive-items small{display:block;font-size:12px;margin-top:4px}
</style></head>''')
assets = Path('app/src/main/assets')
with (assets/'reading-rooms.js').open('a', encoding='utf-8') as f:
    f.write('\n'+(assets/'my-archives.js').read_text(encoding='utf-8'))

p = Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p, 'WebView w=new WebView(this);', 'WebView w=new ReaderViewport(this);')
edit(p, '    final class HomeOnlineBridge {', '''    private String readingUrl, readingTitle;
    private WebView archiveOrigin;
    private int archiveScrollY;

    private void restoreArchiveList(WebView origin){
        if(origin!=archiveOrigin)return;
        final int y=archiveScrollY, visit=session;
        archiveOrigin=null;
        origin.scrollTo(0,y);
        origin.postOnAnimation(()->{
            if(session==visit&&!isDestroyed()&&origin.getVisibility()==View.VISIBLE)origin.scrollTo(0,y);
        });
    }
    private int lastReadingProgress=-1;
    private boolean restoringReading;
    private final Runnable readingCheckpoint=()->saveReading(false);

    private void saveReading(boolean leaving){
        if(article==null)return;
        article.removeCallbacks(readingCheckpoint);
        if(readingUrl!=null&&!restoringReading){
            ReaderViewport view=(ReaderViewport)article;
            int progress=view.readingProgress();
            if(view.scrollLimit()>0&&progress!=lastReadingProgress){
                library.saveProgress(readingUrl,readingTitle,progress);
                lastReadingProgress=progress;
            }
        }
        if(leaving){readingUrl=null;readingTitle=null;lastReadingProgress=-1;restoringReading=false;}
    }
    private void beginReading(){
        String key=ReaderLibrary.archiveKey(lastUrl);
        if(key.isEmpty())return;
        readingUrl=key;
        int progress=library.progress(key);
        lastReadingProgress=progress;
        library.saveProgress(key,readingTitle,progress);
        if(progress==0||Uri.parse(lastUrl).getFragment()!=null)return;
        restoringReading=true;
        final int token=request;
        // Wait for the reader theme and text width to settle, not for iframe content.
        article.evaluateJavascript("document.documentElement.scrollHeight",ignored->{
            if(token==request&&restoringReading)article.postDelayed(()->restoreReading(token,progress,3),80);
        });
        article.postDelayed(()->restoreReading(token,progress,0),800);
    }
    private void restoreReading(int token,int progress,int retries){
        if(token!=request||isDestroyed()||!restoringReading||readingUrl==null)return;
        ReaderViewport view=(ReaderViewport)article;
        if(view.scrollLimit()==0&&retries>0){article.postDelayed(()->restoreReading(token,progress,retries-1),120);return;}
        view.restoreProgress(progress);
        restoringReading=false;
    }
    private boolean canUseArchiveShelf(){
        return !isDestroyed()&&!isFinishing()&&homePageReady&&!extracting&&!storyExiting&&terminal.getVisibility()==View.VISIBLE&&HOME.equals(terminal.getUrl());
    }
    final class HomeOnlineBridge {
        @JavascriptInterface public void readArchiveShelf(){runOnUiThread(()->{
            if(canUseArchiveShelf())terminal.evaluateJavascript("window.__scipArchiveShelf?.("+JSONObject.quote(library.shelf().toString())+")",null);
        });}
        @JavascriptInterface public void openArchive(String url){runOnUiThread(()->{
            String key=ReaderLibrary.archiveKey(url);
            if(key.isEmpty()||!canUseArchiveShelf())return;
            Uri uri=Uri.parse(key);
            if(project(uri))openReader(key,false);
            else openReaderInternal(key,false,briefStory(library.archiveTitle(key)),LORE_COD);
        });}''')
edit(p, '    void setupArticle(){article.setWebViewClient', '''    void setupArticle(){
        article.setOnScrollChangeListener((view,x,y,oldX,oldY)->{
            if(readingUrl==null||restoringReading||storyExiting||extracting)return;
            article.removeCallbacks(readingCheckpoint);article.postDelayed(readingCheckpoint,450);
        });
        article.setOnTouchListener((view,event)->{
            if(event.getActionMasked()==MotionEvent.ACTION_DOWN&&restoringReading)restoringReading=false;
            return false;
        });
        article.setWebViewClient''')
edit(p, '    void cancelArticle(){', '    void cancelArticle(){\n        saveReading(true);')
edit(p, '        if(beginStoryExit())return;', '        if(article.getVisibility()==View.VISIBLE)saveReading(true);\n        if(beginStoryExit())return;')
edit(p, '    @Override protected void onResume(){', '    @Override protected void onPause(){saveReading(false);super.onPause();}\n    @Override protected void onResume(){')
edit(p, '                articleUrl=TerminalArticle.LOCAL+token+".html";', '                readingTitle=data.optString("title",url);\n                articleUrl=TerminalArticle.LOCAL+token+".html";')
edit(p, 'show(article);syncTheme();applyReaderSettings();curtain.setVisibility', 'show(article);syncTheme();applyReaderSettings();beginReading();curtain.setVisibility')
edit(p, 'article.setAlpha(1f);show(article);', 'article.setAlpha(1f);show(article);beginReading();')
edit(p, 'library.toggle(libraryUrl(),libraryUrl(),kind', 'library.toggle(libraryUrl(),readingTitle==null?libraryUrl():readingTitle,kind')

edit(p, '        cancelArticle();session++;lastUrl=url;fromCatalog=catalogSource;', '''        if(!extracting&&article.getVisibility()!=View.VISIBLE){
            archiveOrigin=catalogSource?catalog:terminal;archiveScrollY=archiveOrigin.getScrollY();
        }
        cancelArticle();session++;lastUrl=url;fromCatalog=catalogSource;''')
edit(p, 'show(catalog);catalog.evaluateJavascript("window.__catalogCardReturn?.()",null);message("");return;', 'show(catalog);restoreArchiveList(catalog);catalog.evaluateJavascript("window.__catalogCardReturn?.()",null);message("");return;')
edit(p, 'show(terminal);message("");terminal.requestFocus();', 'show(terminal);restoreArchiveList(terminal);message("");terminal.requestFocus();terminal.evaluateJavascript("window.__scipArchiveReturn?.()",null);')
