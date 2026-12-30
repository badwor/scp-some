package cn.badwor.scip;

import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.webkit.*;
import android.widget.FrameLayout;
import android.widget.TextView;

public final class OnlineActivity extends MainActivity {
    private static final String JOKES=BASE+"catalog-j.html", EXPLAINED=BASE+"catalog-ex.html";
    private TextView indexCover;
    private boolean indexSession;
    private int coverGeneration;
    @Override public SharedPreferences getPreferences(int mode) {return getSharedPreferences("MainActivity",mode);}
    @Override WebView make(boolean js){WebView w=super.make(js);w.setVerticalScrollBarEnabled(false);return w;}
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        indexCover=new TextView(this);indexCover.setGravity(Gravity.CENTER);indexCover.setPadding(dp(20),0,dp(20),0);
        indexCover.setBackgroundColor(0xff081310);indexCover.setTextColor(0xff9ef2c6);indexCover.setTextSize(15);indexCover.setTypeface(Typeface.MONOSPACE);
        indexCover.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        indexCover.setClickable(true);indexCover.setVisibility(View.GONE);indexCover.setElevation(dp(3));
        area.addView(indexCover,new FrameLayout.LayoutParams(-1,-1));
    }
    private boolean index(String url){
        if(url==null)return false;Uri u=Uri.parse(url);if(!official(u))return false;
        String p=u.getPath();return p!=null&&p.matches("/(?:featured-tale-archive|tales-by-genre|top-rated-pages|tag-search)(?:/.*)?");
    }
    private void cover(String url){
        final int generation=++coverGeneration;
        indexCover.setText(url.contains("tale")?"TALES / 正在整理故事索引…":"TOP RATED / 正在读取评分索引…");
        indexCover.setVisibility(View.VISIBLE);
        area.postDelayed(()->{
            if(generation!=coverGeneration||indexCover.getVisibility()!=View.VISIBLE)return;
            cancelArticle();hideCover();message("索引重排未完成，已保留原站。可在右下角重试或用浏览器打开。");
        },16000);
    }
    private void hideCover(){coverGeneration++;if(indexCover!=null)indexCover.setVisibility(View.GONE);}
    private void resetIndex(){if(indexSession){indexSession=false;terminalMode=getPreferences(MODE_PRIVATE).getBoolean("terminal_reader",false);}hideCover();}
    @Override void preference(boolean value){super.preference(value);hideCover();}
    @Override void closeReader(){resetIndex();super.closeReader();}
    @Override void readerBack(){hideCover();super.readerBack();if(terminal.getVisibility()==View.VISIBLE||catalog.getVisibility()==View.VISIBLE)resetIndex();}
    @Override void articleFailure(String text){super.articleFailure(text);hideCover();}
    @Override void fail(String text){super.fail(text);hideCover();}
    @Override boolean isCatalog(String url){return super.isCatalog(url)||JOKES.equals(url)||EXPLAINED.equals(url);}
    @Override void openReader(String url,boolean catalogSource){
        resetIndex();String wiki="https://"+HOST+"/";
        String target=(wiki+"joke-scps").equals(url)?JOKES:(wiki+"scp-ex").equals(url)?EXPLAINED:null;
        if(!catalogSource&&target!=null&&terminal.getVisibility()==View.VISIBLE){message("");show(catalog);catalog.loadUrl(target);return;}
        if(index(url)){indexSession=true;terminalMode=true;cover(url);}
        super.openReader(url,catalogSource);
    }
    @Override void setupCatalog(){
        super.setupCatalog();
        catalog.setWebViewClient(new Client(catalog.getWebViewClient()){
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
                if(!r.isForMainFrame()&&"GET".equals(r.getMethod())){
                    String url=r.getUrl().toString(), api=BASE+"catalog-data/";
                    if(url.startsWith(api)){
                        String name=url.substring(api.length());return SpecialCatalog.accepts(name)?SpecialCatalog.load(name):OnlineSources.catalog(name);
                    }
                }
                return super.shouldInterceptRequest(w,r);
            }
        });
    }
    @Override void setupReader(){super.setupReader();addImages(reader);}
    @Override void setupArticle(){super.setupArticle();addImages(article);}
    private void addImages(WebView view){
        view.setWebViewClient(new Client(view.getWebViewClient()){
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
                WebResourceResponse response=super.shouldInterceptRequest(w,r);
                return response!=null?response:OnlineSources.image(r);
            }
            @Override public void onPageStarted(WebView w,String url,Bitmap f){
                if(w==reader&&indexSession&&reader.getVisibility()==View.VISIBLE){
                    if(terminalMode&&index(url))cover(url);else hideCover();
                }
                super.onPageStarted(w,url,f);
            }
            @Override public void onPageCommitVisible(WebView w,String url){
                super.onPageCommitVisible(w,url);
                if(w==article&&url.equals(articleUrl)&&article.getVisibility()==View.VISIBLE&&!extracting)hideCover();
            }
        });
    }
    @Override protected void onDestroy(){hideCover();super.onDestroy();}
    private static class Client extends WebViewClient {
        private final WebViewClient downstream;
        Client(WebViewClient downstream){this.downstream=downstream;}
        @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return downstream.shouldInterceptRequest(w,r);}
        @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return downstream.shouldOverrideUrlLoading(w,r);}
        @Override public void onPageStarted(WebView w,String u,Bitmap f){downstream.onPageStarted(w,u,f);}
        @Override public void onPageFinished(WebView w,String u){downstream.onPageFinished(w,u);}
        @Override public void onPageCommitVisible(WebView w,String u){downstream.onPageCommitVisible(w,u);}
        @Override public void onReceivedError(WebView w,WebResourceRequest r,WebResourceError e){downstream.onReceivedError(w,r,e);}
        @Override public void onReceivedHttpError(WebView w,WebResourceRequest r,WebResourceResponse e){downstream.onReceivedHttpError(w,r,e);}
    }
}
