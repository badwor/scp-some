from pathlib import Path

def edit(p,a,b):
    s=p.read_text();assert s.count(a)==1,(p,a);p.write_text(s.replace(a,b,1))

r=Path('app/src/main/assets/reading-rooms.js')
with r.open('a') as f:f.write(r'''
;(()=>{
 const stage=$('story-paper'),pile=stage.firstElementChild;let state;
 document.head.append(el('style','#story-paper[data-exit]{background:transparent}'));
 function clear(){if(!state)return;const s=state;state=null;s.anim?.cancel();stage.hidden=true;delete stage.dataset.exit;pile.replaceChildren();s.main.inert=s.prior;}
 window.__storyExitStart=(token,title,desc)=>{
   if(!canMove())return false;clear();window.__storyPaperClose?.();const main=document.querySelector('main');state={token,main,prior:main.inert};main.inert=true;
   const paper=el('div','','paper-sheet');paper.append(el('small','SCiP-NET / TALES'),el('strong',title),el('p',desc||'官网目录未附简介。'),el('span','已归档 / FILED','paper-stamp'));
   pile.replaceChildren(paper);stage.dataset.exit=1;stage.hidden=false;return true;
 };
 window.__storyExitSlide=token=>{const s=state;if(!s||s.token!==token||s.anim)return false;
   s.anim=pile.firstElementChild.animate([{transform:'translateX(0px)'},{transform:'translateX(110vw)'}],{duration:330,easing:'cubic-bezier(.55,.04,.85,.4)',fill:'forwards'});
   s.anim.finished.then(()=>{if(state===s){clear();window.ScipOnline?.storyExitDone(token);}},()=>{});return true;
 };
 window.__storyExitClear=clear;
 reduced.addEventListener?.('change',()=>{if(reduced.matches&&state){const {token}=state;clear();window.ScipOnline?.storyExitDone(token);}});
})();
''')
p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(p,'    private String storyTitle;', '''    private String storyTitle, exitTitle, exitDesc;
    private boolean storyExiting, storyShrinking;
    private android.animation.ValueAnimator storyExitAnimator;''')
edit(p,'        @JavascriptInterface public void storyPaperDone(', '''        @JavascriptInterface public void storyExitDone(int token){runOnUiThread(()->finishStoryExit(token));}
        @JavascriptInterface public void storyPaperDone(''')
edit(p,'        storyPaper=title!=null', '''        exitTitle=title;exitDesc=desc;
        storyPaper=title!=null''')
edit(p,'                if(storyPaper){storyTitle=data.optString', '''                if(exitTitle!=null)exitTitle=briefStory(data.optString(QtitleQ,exitTitle));
                if(storyPaper){storyTitle=data.optString'''.replace('Q',chr(34)))
edit(p,'''    void cancelArticle(){
        request++;''', '''    private boolean beginStoryExit(){
        if(exitTitle==null||extracting||fromCatalog||article.getVisibility()!=View.VISIBLE||!homePageReady||!android.animation.ValueAnimator.areAnimatorsEnabled())return false;
        final int token=request;storyExiting=true;controls.setVisibility(View.GONE);
        article.setTranslationZ(1f);terminal.setVisibility(View.VISIBLE);
        terminal.evaluateJavascript(Qwindow.__storyExitStart?.(Q+token+Q,Q+JSONObject.quote(exitTitle)+Q,Q+JSONObject.quote(exitDesc)+Q)===trueQ,ok->{
            if(!storyExitCurrent(token))return;
            if(!QtrueQ.equals(ok)){finishStoryExit(token);return;}
            terminal.postVisualStateCallback(token,new WebView.VisualStateCallback(){
                @Override public void onComplete(long id){shrinkStoryExit(token);}
            });
            area.postDelayed(()->shrinkStoryExit(token),140);
        });
        area.postDelayed(()->finishStoryExit(token),1300);return true;
    }
    private boolean storyExitCurrent(int token){return storyExiting&&request==token&&!isDestroyed();}
    private void finishStoryExit(int token){if(storyExitCurrent(token))closeReader();}
    private void shrinkStoryExit(int token){
        if(!storyExitCurrent(token)||storyShrinking)return;
        if(article.getWidth()==0||article.getHeight()==0){finishStoryExit(token);return;}
        storyShrinking=true;
        final float sx=Math.min(.76f,(float)dp(380)/article.getWidth()),sy=Math.min(.52f,(float)dp(430)/article.getHeight());
        article.setPivotX(article.getWidth()*.5f);article.setPivotY(article.getHeight()*.5f);
        android.animation.ValueAnimator a=android.animation.ValueAnimator.ofFloat(0f,1f);storyExitAnimator=a;
        a.setDuration(340);a.setInterpolator(new android.view.animation.PathInterpolator(.22f,.68f,.30f,1f));
        a.addUpdateListener(frame->{
            float f=(Float)frame.getAnimatedValue();
            article.setScaleX(1f+(sx-1f)*f);article.setScaleY(1f+(sy-1f)*f);
            article.setAlpha(Math.max(0f,1f-Math.max(0f,f-.34f)/.66f));
            if(android.os.Build.VERSION.SDK_INT>=31&&f>.06f){
                float blur=Math.max(.1f,dp(9)*f);
                article.setRenderEffect(android.graphics.RenderEffect.createBlurEffect(blur,blur,android.graphics.Shader.TileMode.CLAMP));
            }
        });
        a.addListener(new android.animation.AnimatorListenerAdapter(){
            @Override public void onAnimationEnd(android.animation.Animator animation){
                if(!storyExitCurrent(token))return;
                article.setVisibility(View.GONE);
                terminal.evaluateJavascript(Qwindow.__storyExitSlide?.(Q+token+Q)===trueQ,ok->{if(!QtrueQ.equals(ok))finishStoryExit(token);});
            }
        });
        a.start();
    }
    private void clearStoryExit(){
        exitTitle=null;exitDesc=null;if(!storyExiting)return;
        storyExiting=false;storyShrinking=false;
        if(storyExitAnimator!=null){storyExitAnimator.cancel();storyExitAnimator=null;}
        article.setTranslationZ(0f);article.setScaleX(1f);article.setScaleY(1f);
        if(android.os.Build.VERSION.SDK_INT>=31)article.setRenderEffect(null);
        terminal.evaluateJavascript(Qwindow.__storyExitClear?.()Q,null);
    }
    @Override public boolean dispatchTouchEvent(android.view.MotionEvent event){return storyExiting||super.dispatchTouchEvent(event);}
    void cancelArticle(){
        request++;clearStoryExit();'''.replace('Q',chr(34)))
edit(p,'    void readerBack(){\n','''    void readerBack(){
        if(storyExiting){finishStoryExit(request);return;}
        if(beginStoryExit())return;
''')
edit(p,'    @Override public void onBackPressed(){\n','''    @Override public void onBackPressed(){
        if(storyExiting){finishStoryExit(request);return;}
''')

test=Path('scripts/check-story-paper.py')
mark=' $(Qpaper-regressionQ).textContent=QPASSQ;'.replace('Q',chr(39))
edit(test,mark,''' prefs.motion=true;apply();window.ScipOnline={storyExitDone:t=>done.push(t)};
 ok(__storyExitStart(9,title,desc)&&!stage.hidden&&main.inert,'return paper did not open');
 ok(getComputedStyle(stage).backgroundColor==='rgba(0, 0, 0, 0)'&&pile.children.length===1,'return tinted parent or reused stack');
 ok(!__storyExitSlide(8)&&__storyExitSlide(9),'return accepted stale token or lacked slide');
 const exit=pile.firstElementChild.getAnimations()[0];
 ok(exit.effect.getKeyframes().at(-1).transform.includes('110vw'),'paper did not slide right');
 exit.finish();await Promise.resolve();
 ok(stage.hidden&&!main.inert&&done.at(-1)===9,'return did not restore parent');
 ok(__storyExitStart(10,title,desc)&&__storyExitSlide(10),'return could not reopen');
 __storyExitClear();await Promise.resolve();
 ok(stage.hidden&&!main.inert&&!done.includes(10),'return cancellation leaked state');
 prefs.motion=false;apply();ok(!__storyExitStart(11,title,desc)&&stage.hidden,'disabled motion opened return layer');
'''+mark)
