package cn.badwor.scip;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.io.*;
import org.json.JSONTokener;

public class MainActivity extends Activity {
    static final String HOME="https://appassets.androidplatform.net/index.html";
    static final String HOST="scp-wiki-cn.wikidot.com";
    static final int PICK=11,SAVE=12;
    WebView terminal,reader,article;
    LinearLayout page;
    TextView error;
    ProgressBar bar;
    Button modeButton;
    String lastUrl,extractor,template;
    ValueCallback<Uri[]> pending;
    byte[] png;
    boolean resetHistory,terminalMode,readerReady,readerFailed;
    int requestId;
    int dp(int v){return Math.round(v*getResources().getDisplayMetrics().density);}
    boolean official(Uri u){return "https".equals(u.getScheme())&&HOST.equalsIgnoreCase(u.getEncodedAuthority());}
    void notice(String s){Toast.makeText(this,s,Toast.LENGTH_SHORT).show();}
    void browser(Uri u){
        if(!"https".equals(u.getScheme())||u.getHost()==null||u.getUserInfo()!=null)return;
        try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(Exception e){notice("未找到可用浏览器");}
    }
    WebView make(boolean js){
        WebView w=new WebView(this);WebSettings s=w.getSettings();
        s.setJavaScriptEnabled(js);s.setDomStorageEnabled(js);s.setAllowFileAccess(false);s.setAllowContentAccess(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setJavaScriptCanOpenWindowsAutomatically(false);
        CookieManager.getInstance().setAcceptThirdPartyCookies(w,false);return w;
    }
    Button action(LinearLayout row,String label,Runnable run){
        Button b=new Button(this);b.setText(label);b.setTextSize(13);b.setTextColor(0xff9ef2c6);b.setBackgroundColor(0xff10231d);
        b.setMinWidth(0);b.setMinimumWidth(0);b.setPadding(0,0,0,0);b.setOnClickListener(v->run.run());row.addView(b,new LinearLayout.LayoutParams(0,dp(48),1));return b;
    }
    void original(){article.setVisibility(View.GONE);reader.setVisibility(View.VISIBLE);modeButton.setText("终端模式");}
    void applyReaderMode(boolean user){
        int token=++requestId;
        original();
        if(!terminalMode||!readerReady||readerFailed||page.getVisibility()!=View.VISIBLE)return;
        final String url=reader.getUrl();
        if(url==null||!official(Uri.parse(url))||extractor==null||template==null){if(user)notice("无法提取正文，已保留原站");return;}
        reader.evaluateJavascript(extractor,result->{
            if(token!=requestId||!terminalMode||!url.equals(reader.getUrl())||page.getVisibility()!=View.VISIBLE)return;
            String html=TerminalArticle.render(template,result,url);
            if(html==null){if(user)notice("这页无法可靠提取正文，已保留原站");return;}
            article.loadDataWithBaseURL(TerminalArticle.LOCAL,html,"text/html","UTF-8",null);
            article.setVisibility(View.VISIBLE);reader.setVisibility(View.GONE);modeButton.setText("原站模式");
        });
    }
    void toggleReaderMode(){
        terminalMode=article.getVisibility()!=View.VISIBLE;
        getPreferences(MODE_PRIVATE).edit().putBoolean("terminal_reader",terminalMode).apply();applyReaderMode(true);
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        terminalMode=getPreferences(MODE_PRIVATE).getBoolean("terminal_reader",false);
        extractor=TerminalArticle.asset(this,"reader-mode.js");template=TerminalArticle.asset(this,"reader-page.html");
        FrameLayout root=new FrameLayout(this);root.setBackgroundColor(0xff081310);
        if(android.os.Build.VERSION.SDK_INT>=30){
            getWindow().setDecorFitsSystemWindows(false);
            root.setOnApplyWindowInsetsListener((v,in)->{
                android.graphics.Insets pad=in.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());v.setPadding(pad.left,pad.top,pad.right,pad.bottom);return WindowInsets.CONSUMED;
            });
        }
        terminal=make(true);terminal.setBackgroundColor(0xff081310);root.addView(terminal);
        page=new LinearLayout(this);page.setOrientation(LinearLayout.VERTICAL);page.setVisibility(View.GONE);page.setBackgroundColor(0xff081310);root.addView(page);
        LinearLayout row=new LinearLayout(this);page.addView(row);
        action(row,"← 终端",this::closeReader);action(row,"上一页",this::readerBack);
        modeButton=action(row,"终端模式",this::toggleReaderMode);
        action(row,"重试",()->{if(lastUrl!=null)reader.loadUrl(lastUrl);});action(row,"浏览器 ↗",()->{if(lastUrl!=null)browser(Uri.parse(lastUrl));});
        bar=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);page.addView(bar,-1,dp(3));
        error=new TextView(this);error.setPadding(dp(12),dp(8),dp(12),dp(8));error.setTextColor(Color.WHITE);error.setVisibility(View.GONE);page.addView(error);
        FrameLayout readingArea=new FrameLayout(this);page.addView(readingArea,new LinearLayout.LayoutParams(-1,0,1));
        reader=make(true);reader.getSettings().setBuiltInZoomControls(true);reader.getSettings().setDisplayZoomControls(false);reader.getSettings().setUseWideViewPort(true);reader.getSettings().setLoadWithOverviewMode(true);
        readingArea.addView(reader,new FrameLayout.LayoutParams(-1,-1));
        article=make(false);article.setBackgroundColor(0xff081310);article.setVisibility(View.GONE);readingArea.addView(article,new FrameLayout.LayoutParams(-1,-1));
        setContentView(root);
        article.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
                Uri u=r.getUrl();if(!r.isForMainFrame())return true;
                if(u.toString().startsWith(TerminalArticle.LOCAL+"#"))return false;
                if(r.hasGesture()){
                    if(official(u)){if(Uri.parse(lastUrl).buildUpon().fragment(null).build().equals(u.buildUpon().fragment(null).build())&&u.getFragment()==null){terminalMode=false;getPreferences(MODE_PRIVATE).edit().putBoolean("terminal_reader",false).apply();original();}
                    else reader.loadUrl(u.toString());}
                    else browser(u);
                }
                return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&!TerminalArticle.LOCAL.equals(r.getUrl().toString())?blocked():null;}
        });
        terminal.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
                if(HOME.equals(r.getUrl().toString()))try{return new WebResourceResponse("text/html","UTF-8",getAssets().open("index.html"));}catch(IOException e){return blocked();}
                if(r.isForMainFrame())return blocked();return null;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
                if(!r.isForMainFrame()||!HOME.equals(w.getUrl()))return true;
                Uri u=r.getUrl();if(official(u))openReader(u.toString());
                else if("sciplocal://export/card".equals(u.toString())&&r.hasGesture())exportCard();return true;
            }
        });
        terminal.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onShowFileChooser(WebView w,ValueCallback<Uri[]> cb,FileChooserParams params){
                if(!HOME.equals(w.getUrl())||pending!=null)return false;pending=cb;
                try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*").putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"image/jpeg","image/png","image/webp"}),PICK);}
                catch(Exception e){pending=null;cb.onReceiveValue(null);}return true;
            }
        });
        reader.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
                Uri u=r.getUrl();if(!r.isForMainFrame())return !"https".equals(u.getScheme());
                if(official(u))return false;if(r.hasGesture())browser(u);return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return r.isForMainFrame()&&!official(r.getUrl())?blocked():null;}
            @Override public void onPageStarted(WebView w,String url,android.graphics.Bitmap favicon){
                readerReady=false;readerFailed=false;requestId++;modeButton.setEnabled(false);original();
                if(!official(Uri.parse(url)))return;lastUrl=url;error.setVisibility(View.GONE);bar.setVisibility(View.VISIBLE);
            }
            @Override public void onPageFinished(WebView w,String url){
                if(!url.equals(lastUrl)||!official(Uri.parse(url))||page.getVisibility()!=View.VISIBLE)return;
                if(resetHistory){w.clearHistory();resetHistory=false;}
                readerReady=true;modeButton.setEnabled(!readerFailed);applyReaderMode(false);
            }
            @Override public void onReceivedError(WebView w,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()&&official(r.getUrl()))fail(e.getDescription().toString());}
            @Override public void onReceivedHttpError(WebView w,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame())fail("HTTP "+e.getStatusCode());}
        });
        reader.setWebChromeClient(new WebChromeClient(){@Override public void onProgressChanged(WebView w,int p){bar.setProgress(p);bar.setVisibility(p==100?View.INVISIBLE:View.VISIBLE);}});
        terminal.loadUrl(HOME);
    }
    WebResourceResponse blocked(){return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",java.util.Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));}
    void fail(String reason){readerFailed=true;requestId++;modeButton.setEnabled(false);original();error.setText("中文分部加载失败："+reason+"。可重试或在浏览器打开。");error.setVisibility(View.VISIBLE);}
    void openReader(String url){lastUrl=url;resetHistory=true;readerReady=false;modeButton.setEnabled(false);original();terminal.setVisibility(View.GONE);page.setVisibility(View.VISIBLE);reader.loadUrl(url);reader.requestFocus();}
    void closeReader(){readerReady=false;requestId++;reader.stopLoading();reader.loadUrl("about:blank");article.stopLoading();article.loadData("","text/html",null);page.setVisibility(View.GONE);terminal.setVisibility(View.VISIBLE);terminal.requestFocus();}
    void readerBack(){if(!resetHistory&&reader.canGoBack())reader.goBack();else closeReader();}
    @Override public void onBackPressed(){
        if(page.getVisibility()==View.VISIBLE){readerBack();return;}
        terminal.evaluateJavascript("(()=>{if(!$('boot').hidden){$('skip').click();return true}if($('drawer').open){$('close').click();return true}const b=document.querySelector('#desk:not([hidden]) > section:not([hidden]) .back');if(b){b.click();return true}return false})()",v->{if(!"true".equals(v))moveTaskToBack(true);});
    }
    void exportCard(){
        if(png!=null)return;
        terminal.evaluateJavascript("document.getElementById('badge').toDataURL('image/png')",json->{
            try{String url=(String)new JSONTokener(json).nextValue();if(!url.startsWith("data:image/png;base64,"))throw new IOException();png=Base64.decode(url.substring(url.indexOf(',')+1),Base64.DEFAULT);startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/png").putExtra(Intent.EXTRA_TITLE,"SCiP-"+System.currentTimeMillis()+".png"),SAVE);}
            catch(Exception e){png=null;notice("导出失败");}
        });
    }
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);Uri u=result==RESULT_OK&&data!=null?data.getData():null;
        if(u!=null&&!"content".equals(u.getScheme()))u=null;
        if(request==PICK&&pending!=null){ValueCallback<Uri[]> cb=pending;pending=null;cb.onReceiveValue(u==null?null:new Uri[]{u});}
        if(request==SAVE){byte[] bytes=png;png=null;if(bytes==null||u==null)return;final Uri dest=u;
            new Thread(()->{try(OutputStream out=getContentResolver().openOutputStream(dest,"wt")){if(out==null)throw new IOException();out.write(bytes);}catch(Exception e){runOnUiThread(()->notice("保存失败"));return;}runOnUiThread(()->notice("工作证已保存"));}).start();}
    }
    @Override protected void onDestroy(){requestId++;if(pending!=null)pending.onReceiveValue(null);terminal.destroy();reader.destroy();article.destroy();super.onDestroy();}
}
