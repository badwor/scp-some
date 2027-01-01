from pathlib import Path

def edit(p,a,b):
    s=p.read_text(encoding='utf-8');assert s.count(a)==1,(p,a);p.write_text(s.replace(a,b,1),encoding='utf-8')

h=Path('index.html')
edit(h,'splash=home||profile||settings,',"about=kind==='lore',splash=home||profile||settings||about,")
edit(h,"settings?'SETTINGS':'SCP CODE'","settings?'SETTINGS':about?'ABOUT-SCP':'SCP CODE'")
edit(h,'if(reveal&&!profile&&!settings)printRows','if(reveal&&about)window.__flyLoreRows?.();if(reveal&&!profile&&!settings&&!about)printRows')
r=Path('app/src/main/assets/reading-rooms.js')
edit(r,"if(id==='lore'&&!page.hidden)window.__flyLoreRows();","if(id==='lore'&&!page.hidden)transition('lore');")
edit(r,"if(row&&loreLinks.contains(row))openWiki(row.dataset.loreSlug,row.querySelector('.lore-title').textContent);",'''if(!row||!loreLinks.contains(row))return;
        const slug=row.dataset.loreSlug,title=row.querySelector('.lore-title').textContent;
        if(window.ScipOnline?.openLore)window.ScipOnline.openLore(slug,title);else openWiki(slug,title);''')
with r.open('a',encoding='utf-8') as f:f.write(Path('app/src/main/assets/lore-cod.js').read_text(encoding='utf-8'))
p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p,'    private String storyTitle, exitTitle, exitDesc;', '''    private static final String LORE_COD=Q__LORE_COD__Q;
    private String storyTitle, exitTitle, exitDesc;'''.replace('Q',chr(34)))
edit(p,'        @JavascriptInterface public void openStory(','''        @JavascriptInterface public void openLore(String slug,String title){
            if(slug==null||!slug.matches(Q[a-z0-9][a-z0-9-]{0,99}Q))return;
            runOnUiThread(()->{
                if(isDestroyed()||!homePageReady||storyExiting||terminal.getVisibility()!=View.VISIBLE||extracting)return;
                openReaderInternal(Qhttps://Q+HOST+Q/Q+slug,false,briefStory(title),LORE_COD);
            });
        }
        @JavascriptInterface public void openStory('''.replace('Q',chr(34)))
edit(p,'        syncTheme();applyReaderSettings();', '''        syncTheme();applyReaderSettings();
        if(LORE_COD.equals(exitDesc))article.evaluateJavascript(TerminalArticle.asset(this,Qlore-line-reveal.jsQ),null);'''.replace('Q',chr(34)))
edit(p,'        final int token=request;storyExiting=true;controls.setVisibility(View.GONE);','''        final int token=request;storyExiting=true;controls.setVisibility(View.GONE);
        if(LORE_COD.equals(exitDesc)){
            terminal.setVisibility(View.VISIBLE);article.setVisibility(View.GONE);
            terminal.evaluateJavascript(Qwindow.__loreCodExit?.(Q+token+Q)===trueQ,ok->{if(!QtrueQ.equals(ok))finishStoryExit(token);});
            // Leave time for the COD close log, hold, and downward slide.
            area.postDelayed(()->finishStoryExit(token),2500);return true;
        }'''.replace('Q',chr(34)))
t=Path('scripts/check-room-directory.py')
edit(t,"   ok(rows[0].getAnimations().some(a=>a.effect.getTiming().duration===260)===motion,'lore row motion');",'''   ok($('boot').hidden!==motion,'ABOUT-SCP motion preference');
   if(motion){
     ok($('bootTitle').textContent==='ABOUT-SCP'&&$('loader').hidden,'ABOUT-SCP must use text-only splash');
     $('skip').click();ok($('boot').hidden,'ABOUT-SCP skip');
     window.__flyLoreRows();
     ok(rows[0].getAnimations().some(a=>a.effect.getTiming().duration===260),'lore row staggering');
   }''')
edit(t,"     b.click();ok(routes.length===before+1&&routes.at(-1)===slug,'wrong lore dispatch '+i);",'''     window.ScipOnline={openLore:(target,label)=>routes.push(target===slug&&label===title?target:null)};
     try{b.click();}finally{delete window.ScipOnline;}
     ok(routes.length===before+1&&routes.at(-1)===slug,'wrong lore dispatch '+i);''')
