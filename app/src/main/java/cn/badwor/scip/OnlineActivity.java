package cn.badwor.scip;

import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.webkit.*;

public final class OnlineActivity extends MainActivity {
    private static final String JOKES=BASE+"catalog-j.html", EXPLAINED=BASE+"catalog-ex.html";
    @Override public SharedPreferences getPreferences(int mode) {return getSharedPreferences("MainActivity",mode);}
    @Override boolean isCatalog(String url){return super.isCatalog(url)||JOKES.equals(url)||EXPLAINED.equals(url);}
    @Override void openReader(String url,boolean catalogSource){
        String wiki="https://"+HOST+"/";
        String target=(wiki+"joke-scps").equals(url)?JOKES:(wiki+"scp-ex").equals(url)?EXPLAINED:null;
        if(!catalogSource&&target!=null&&terminal.getVisibility()==android.view.View.VISIBLE){message("");show(catalog);catalog.loadUrl(target);return;}
        super.openReader(url,catalogSource);
    }
    @Override void setupCatalog(){
        super.setupCatalog();
        catalog.setWebViewClient(new Client(catalog.getWebViewClient()){
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
                if(!r.isForMainFrame()&&"GET".equals(r.getMethod())){
                    String url=r.getUrl().toString(), api=BASE+"catalog-data/";
                    if(url.startsWith(api)){
                        String name=url.substring(api.length());
                        return SpecialCatalog.accepts(name)?SpecialCatalog.load(name):OnlineSources.catalog(name);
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
        });
    }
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
