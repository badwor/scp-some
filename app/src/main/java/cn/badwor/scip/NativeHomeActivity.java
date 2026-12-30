package cn.badwor.scip;

import android.animation.ValueAnimator;
import android.app.Activity;
import android.app.Dialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.view.animation.PathInterpolator;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Native controls following the original CN-07 terminal's screen order, spacing, theme and motion. */
public final class NativeHomeActivity extends Activity {
    private static final String PREF="native_shell";
    private SharedPreferences prefs;
    private FrameLayout root,overlay;
    private LinearLayout main,content,drawerPanel;
    private Button navButton;
    private ScrollView scroll;
    private Dialog drawerDialog;
    private String theme="green",current="home";
    private boolean alert,motion=true,booting=true,entered;
    private final Handler handler=new Handler(Looper.getMainLooper());
    private int dp(float v){return (int)(v*getResources().getDisplayMetrics().density+.5f);}
    private int bg(){return alert?0xff000000:"blue".equals(theme)?0xff09131f:"gold".equals(theme)?0xff18140e:"gray".equals(theme)?0xff101115:0xff081310;}
    private int ink(){return alert?0xffff998a:"blue".equals(theme)?0xff96d5ff:"gold".equals(theme)?0xffffd28b:"gray".equals(theme)?0xffe9e9ed:0xff9ef2c6;}
    private int edge(){return alert?0xff66332f:"blue".equals(theme)?0xff304f69:"gold".equals(theme)?0xff655334:"gray".equals(theme)?0xff474952:0xff34574a;}
    private int muted(){return alert?0xffc1aaaa:"blue".equals(theme)?0xffa1b9ce:"gold".equals(theme)?0xffc1b398:"gray".equals(theme)?0xffaaaeb8:0xff9ab4a8;}
    private int panel(){return alert?0xff100c0c:"blue".equals(theme)?0xff102338:"gold".equals(theme)?0xff292217:"gray".equals(theme)?0xff202127:0xff10231d;}
    private GradientDrawable shape(int color,int line,int radius){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));if(line!=0)d.setStroke(dp(1),line);return d;}
    private TextView text(String s,float size,int color){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);t.setIncludeFontPadding(true);return t;}
    @Override public void onCreate(Bundle b){super.onCreate(b);prefs=getSharedPreferences(PREF,MODE_PRIVATE);theme=prefs.getString("theme","green");alert=prefs.getBoolean("alert",false);motion=prefs.getBoolean("motion",true);getWindow().setStatusBarColor(0xff000000);getWindow().setNavigationBarColor(bg());buildShell();showBoot();}
    private void buildShell(){root=new FrameLayout(this);root.setBackgroundColor(bg());main=new LinearLayout(this);main.setOrientation(LinearLayout.VERTICAL);main.setPadding(dp(18),0,dp(18),0);root.addView(main,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout header=new LinearLayout(this);header.setGravity(Gravity.CENTER_VERTICAL);header.setMinimumHeight(dp(69));header.setPadding(0,dp(8),0,dp(8));
        navButton=plain("☰",24);navButton.setContentDescription("打开侧边栏");navButton.setVisibility(View.GONE);navButton.setOnClickListener(v->openDrawer());header.addView(navButton,new LinearLayout.LayoutParams(dp(44),dp(48)));
        TextView id=text("SCiP-NET / CN-07",12,ink());id.setLetterSpacing(.08f);header.addView(id,new LinearLayout.LayoutParams(0,-2,1));TextView clock=text(clock(),12,muted());clock.setTypeface(Typeface.MONOSPACE);header.addView(clock);handler.postDelayed(new Runnable(){public void run(){if(!isFinishing()){clock.setText(clock());handler.postDelayed(this,1000);}}},1000);main.addView(header);
        View rule=new View(this);rule.setBackgroundColor(edge());main.addView(rule,new LinearLayout.LayoutParams(-1,dp(1)));
        scroll=new ScrollView(this);scroll.setVerticalScrollBarEnabled(false);scroll.setFillViewport(true);content=new LinearLayout(this);content.setOrientation(LinearLayout.VERTICAL);content.setPadding(0,0,0,dp(48));scroll.addView(content);main.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout footer=new LinearLayout(this);footer.setGravity(Gravity.CENTER_VERTICAL);footer.setMinimumHeight(dp(42));TextView a=text("非官方 · CN-07",11,muted());footer.addView(a,new LinearLayout.LayoutParams(0,-2,1));footer.addView(text("BUILD / 02",11,muted()));main.addView(footer);
        setContentView(root);root.setVisibility(View.INVISIBLE);
    }
    private String clock(){return new SimpleDateFormat("HH:mm:ss",Locale.getDefault()).format(new Date());}
    private Button plain(String s,int size){Button b=new Button(this);b.setAllCaps(false);b.setText(s);b.setTextSize(size);b.setTextColor(ink());b.setMinHeight(dp(44));b.setPadding(dp(6),0,dp(6),0);b.setBackground(shape(0x00000000,0,4));return b;}
    private Button terminalButton(String s,boolean filled){Button b=new Button(this);b.setAllCaps(false);b.setText(s);b.setTextSize(15);b.setTextColor(filled?bg():ink());b.setMinHeight(dp(48));b.setPadding(dp(12),dp(8),dp(12),dp(8));b.setBackground(shape(filled?ink():panel(),edge(),4));return b;}
    private void clear(){content.removeAllViews();}
    private void showBoot(){
        root.setVisibility(View.VISIBLE);
        overlay=new FrameLayout(this);overlay.setBackgroundColor(bg());overlay.setClickable(true);root.addView(overlay,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setPadding(dp(30),0,dp(30),0);FrameLayout.LayoutParams bp=new FrameLayout.LayoutParams(-1,-2,Gravity.CENTER);overlay.addView(box,bp);
        LinearLayout labels=new LinearLayout(this);TextView sys=text("CN-07 / SYSTEM",12,muted()),pct=text("0%",12,muted());sys.setTypeface(Typeface.MONOSPACE);pct.setTypeface(Typeface.MONOSPACE);labels.addView(sys,new LinearLayout.LayoutParams(0,-2,1));labels.addView(pct);box.addView(labels);
        ProgressBar progress=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(100);progress.setProgressTintList(android.content.res.ColorStateList.valueOf(ink()));progress.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(edge()));LinearLayout.LayoutParams pp=new LinearLayout.LayoutParams(-1,dp(3));pp.topMargin=dp(12);box.addView(progress,pp);
        Button skip=plain("跳过 ›",14);skip.setTextColor(muted());FrameLayout.LayoutParams kp=new FrameLayout.LayoutParams(-2,dp(46),Gravity.BOTTOM|Gravity.END);kp.setMargins(0,0,dp(18),dp(18));overlay.addView(skip,kp);skip.setOnClickListener(v->finishBoot());
        if(!motion){finishBoot();return;}
        ValueAnimator anim=ValueAnimator.ofInt(0,100);anim.setDuration(1950);anim.setInterpolator(new android.view.animation.LinearInterpolator());anim.addUpdateListener(a->{int n=(int)a.getAnimatedValue();progress.setProgress(n);pct.setText(n+"%");});anim.addListener(new android.animation.AnimatorListenerAdapter(){@Override public void onAnimationEnd(android.animation.Animator a){finishBoot();}});anim.start();overlay.setOnClickListener(v->finishBoot());
    }
    private void finishBoot(){if(!booting)return;booting=false;if(overlay!=null){root.removeView(overlay);overlay=null;}showGate();}
    private void showGate(){current="gate";if(navButton!=null)navButton.setVisibility(View.GONE);clear();LinearLayout gate=new LinearLayout(this);gate.setOrientation(LinearLayout.VERTICAL);gate.setGravity(Gravity.CENTER);gate.setPadding(0,dp(36),0,dp(54));content.addView(gate,new LinearLayout.LayoutParams(-1,-1));android.widget.ImageView logo=new android.widget.ImageView(this);logo.setImageResource(R.drawable.emblem);logo.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(126),dp(126));lp.bottomMargin=dp(14);gate.addView(logo,lp);
        TextView title=text("SCP 基金会终端",25,0xffedf1ef);title.setGravity(Gravity.CENTER);gate.addView(title);TextView motto=text("控制 · 收容 · 保护",13,ink());motto.setGravity(Gravity.CENTER);motto.setLetterSpacing(.22f);LinearLayout.LayoutParams mp=new LinearLayout.LayoutParams(-1,-2);mp.topMargin=dp(5);mp.bottomMargin=dp(42);gate.addView(motto,mp);
        Button enter=terminalButton("接入终端 →",true);enter.setGravity(Gravity.CENTER);LinearLayout.LayoutParams ep=new LinearLayout.LayoutParams(Math.min(dp(254),getResources().getDisplayMetrics().widthPixels-dp(72)),dp(50));ep.bottomMargin=dp(12);gate.addView(enter,ep);TextView clearance=text("本地演示 / 模拟权限 02",11,muted());clearance.setGravity(Gravity.CENTER);gate.addView(clearance);enter.setOnClickListener(v->{entered=true;if(navButton!=null)navButton.setVisibility(View.VISIBLE);showHome(true);});animateRows(gate,66,250);}
    private void showHome(boolean code){current="home";clear();content.setPadding(0,0,0,dp(48));
        LinearLayout intro=new LinearLayout(this);intro.setOrientation(LinearLayout.VERTICAL);intro.setGravity(Gravity.CENTER);intro.setPadding(0,dp(38),0,dp(34));
        LinearLayout brand=new LinearLayout(this);brand.setGravity(Gravity.CENTER);android.widget.ImageView small=new android.widget.ImageView(this);small.setImageResource(R.drawable.emblem);small.setBackgroundColor(0x00000000);small.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);LinearLayout.LayoutParams sp=new LinearLayout.LayoutParams(dp(60),dp(60));sp.rightMargin=dp(13);brand.addView(small,sp);TextView word=text("SCP",49,0xffffffff);word.setTypeface(Typeface.create("sans-serif",Typeface.BOLD));word.setLetterSpacing(-.03f);brand.addView(word);intro.addView(brand);
        TextView motto=text("控制 · 收容 · 保护",15,ink());motto.setGravity(Gravity.CENTER);motto.setLetterSpacing(.25f);LinearLayout.LayoutParams m=new LinearLayout.LayoutParams(-1,-2);m.topMargin=dp(18);intro.addView(motto,m);
        TextView atmosphere=text("本站地下三层已于一九九七年封闭。\n如电梯在该层停靠，请勿为他人留门。",13,muted());atmosphere.setGravity(Gravity.CENTER);atmosphere.setLineSpacing(dp(5),1);LinearLayout.LayoutParams ap=new LinearLayout.LayoutParams(-1,-2);ap.topMargin=dp(14);intro.addView(atmosphere,ap);content.addView(intro);
        feed("终端新文","本地原创","交班簿","DEMO-004 / EUCLID","地下三层封闭后的第一个星期一，值班员在交班簿上发现一行铅笔字。",()->openLegacy("library"));
        feed("随机摘录","换一篇 ↻","下行列车","DEMO-003 / KETER","列车在没有铺设轨道的隧道内运行。车窗外可见本站在不同季节的景象。",()->openLegacy("library"));
        section("最近调阅","清除");line("尚无近期调阅记录");section("内部通讯","3 封未读");line("●　站点主管办公室　·　关于地下三层电梯停靠");line("●　伦理委员会　·　第 17 号实验申请处理结果");section("站点状态","CN-07 / 模拟");line(alert?"▲ 演练中　/　模拟收容失效":"● 正常运行　/　收容系统在线");
        if(alert){TextView warning=text("▲ 演练中 / 模拟收容失效，请撤离 B 区",13,ink());warning.setPadding(dp(10),dp(10),dp(10),dp(10));warning.setBackgroundColor(0x18ffffff);content.addView(warning,0);root.addView(new AlarmLayer(),new FrameLayout.LayoutParams(-1,-1));}
        if(code)codeTransition();else animateRows(content,30,42);
    }
    private void feed(String title,String tag,String headline,String meta,String excerpt,Runnable action){LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setPadding(dp(16),dp(6),dp(16),dp(17));box.setBackground(shape(panel(),0,4));LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);TextView h=text(title,13,ink());h.setLetterSpacing(.12f);row.addView(h,new LinearLayout.LayoutParams(0,-2,1));row.addView(text(tag,11,muted()));box.addView(row);View line=new View(this);line.setBackgroundColor(edge());LinearLayout.LayoutParams rlp=new LinearLayout.LayoutParams(-1,dp(1));rlp.topMargin=dp(5);box.addView(line,rlp);TextView name=text(headline,19,0xffedf1ef);LinearLayout.LayoutParams np=new LinearLayout.LayoutParams(-1,-2);np.topMargin=dp(13);box.addView(name,np);TextView sub=text(meta,11,muted());LinearLayout.LayoutParams subp=new LinearLayout.LayoutParams(-1,-2);subp.topMargin=dp(3);box.addView(sub,subp);TextView ex=text(excerpt,14,0xffdce7e1);ex.setLineSpacing(dp(4),1);LinearLayout.LayoutParams xp=new LinearLayout.LayoutParams(-1,-2);xp.topMargin=dp(11);box.addView(ex,xp);TextView read=text("阅读全文 →",13,ink());LinearLayout.LayoutParams rp=new LinearLayout.LayoutParams(-1,-2);rp.topMargin=dp(10);box.addView(read,rp);box.setOnClickListener(v->action.run());LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(-1,-2);bp.bottomMargin=dp(20);content.addView(box,bp);}
    private void section(String title,String trailing){LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setMinimumHeight(dp(44));TextView h=text(title,13,ink());h.setLetterSpacing(.12f);row.addView(h,new LinearLayout.LayoutParams(0,-2,1));row.addView(text(trailing,11,muted()));content.addView(row);View rule=new View(this);rule.setBackgroundColor(edge());content.addView(rule,new LinearLayout.LayoutParams(-1,dp(1)));}
    private void line(String value){TextView t=text(value,13,muted());t.setPadding(0,dp(13),0,dp(13));content.addView(t);View rule=new View(this);rule.setBackgroundColor(edge());content.addView(rule,new LinearLayout.LayoutParams(-1,dp(1)));}
    private void codeTransition(){
        if(!motion){animateRows(content,35,36);return;}
        overlay=new FrameLayout(this);overlay.setBackgroundColor(bg());overlay.setClickable(true);root.addView(overlay,new FrameLayout.LayoutParams(-1,-1));
        TextView title=text("│  SCP CODE  │",27,ink());title.setTypeface(Typeface.MONOSPACE,Typeface.BOLD);title.setGravity(Gravity.CENTER);overlay.addView(title,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout signal=new LinearLayout(this);signal.setOrientation(LinearLayout.VERTICAL);signal.setGravity(Gravity.CENTER_HORIZONTAL);signal.setPadding(dp(8),0,dp(8),0);
        TextView station=text("SCiP-NET / CN-07",11,muted());station.setTypeface(Typeface.MONOSPACE);station.setLetterSpacing(.12f);station.setGravity(Gravity.CENTER);
        TextView caption=text(alert?"演练中 · B 区封锁":"欢迎接入 · 研究员 07",12,muted());caption.setTypeface(Typeface.MONOSPACE);caption.setGravity(Gravity.CENTER);
        signal.addView(station,new LinearLayout.LayoutParams(-1,0,1));signal.addView(caption,new LinearLayout.LayoutParams(-1,0,1));
        FrameLayout.LayoutParams signalLp=new FrameLayout.LayoutParams(Math.min(getResources().getDisplayMetrics().widthPixels-dp(48),dp(350)),dp(142),Gravity.CENTER);overlay.addView(signal,signalLp);
        title.setScaleX(1.25f);title.setScaleY(1.25f);title.setAlpha(.56f);blurText(title,dp(8));
        signal.setAlpha(0f);ValueAnimator anim=ValueAnimator.ofFloat(0f,1f);anim.setDuration(1350);anim.addUpdateListener(a->{float x=(float)a.getAnimatedValue();if(x<.37f){float f=x/.37f;title.setScaleX(1.25f-.25f*f);title.setScaleY(1.25f-.25f*f);title.setAlpha(.56f+.44f*f);blurText(title,dp(8)*(1-f));signal.setAlpha(Math.max(0,Math.min(1,(x-.10f)/.21f)));}else if(x<.66f){title.setScaleX(1f);title.setScaleY(1f);title.setAlpha(1f);blurText(title,0);signal.setAlpha(1f);}else{float f=(x-.66f)/.34f;title.setScaleX(1f-.38f*f);title.setScaleY(1f-.38f*f);title.setAlpha(1f-f);blurText(title,dp(10)*f);signal.setAlpha(Math.max(0,1-f));}});anim.addListener(new android.animation.AnimatorListenerAdapter(){@Override public void onAnimationEnd(android.animation.Animator a){if(overlay!=null){root.removeView(overlay);overlay=null;}animateRows(content,34,35);}});overlay.setOnClickListener(v->anim.end());anim.start();
    }
    private void blurText(View view,float radius){
        if(android.os.Build.VERSION.SDK_INT>=31){view.setRenderEffect(radius>.2f?android.graphics.RenderEffect.createBlurEffect(radius,radius,android.graphics.Shader.TileMode.CLAMP):null);return;}
        android.graphics.Paint layer=new android.graphics.Paint(3);if(radius>.2f)layer.setMaskFilter(new android.graphics.BlurMaskFilter(radius,android.graphics.BlurMaskFilter.Blur.NORMAL));view.setLayerType(View.LAYER_TYPE_SOFTWARE,layer);view.setLayerPaint(layer);
    }

    private void animateRows(ViewGroup group,long start,long step){if(!motion)return;int count=group.getChildCount();for(int i=0;i<count;i++){View v=group.getChildAt(i);v.setAlpha(0);v.animate().alpha(1).setStartDelay(start+i*step).setDuration(205).setInterpolator(new PathInterpolator(.22f,.61f,.36f,1f)).start();}}
    private void openDrawer(){if(drawerDialog!=null&&drawerDialog.isShowing())return;drawerDialog=new Dialog(this);drawerDialog.requestWindowFeature(Window.FEATURE_NO_TITLE);FrameLayout frame=new FrameLayout(this);frame.setBackgroundColor(0x99000000);drawerPanel=new LinearLayout(this);drawerPanel.setOrientation(LinearLayout.VERTICAL);drawerPanel.setPadding(dp(21),dp(12),dp(21),dp(12));drawerPanel.setBackgroundColor(bg());FrameLayout.LayoutParams pp=new FrameLayout.LayoutParams(Math.min((int)(getResources().getDisplayMetrics().widthPixels*.86f),dp(334)),-1,Gravity.START);frame.addView(drawerPanel,pp);
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);TextView heading=text("终端导航 / 02",12,ink());heading.setLetterSpacing(.1f);top.addView(heading,new LinearLayout.LayoutParams(0,-2,1));Button close=plain("×",25);close.setContentDescription("关闭侧边栏");top.addView(close,new LinearLayout.LayoutParams(dp(46),dp(46)));drawerPanel.addView(top);android.widget.ImageView logo=new android.widget.ImageView(this);logo.setImageResource(R.drawable.emblem);logo.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(58),dp(58));lp.gravity=Gravity.CENTER_HORIZONTAL;lp.topMargin=dp(13);lp.bottomMargin=dp(18);drawerPanel.addView(logo,lp);
        ScrollView navScroll=new ScrollView(this);navScroll.setVerticalScrollBarEnabled(false);LinearLayout nav=new LinearLayout(this);nav.setOrientation(LinearLayout.VERTICAL);navScroll.addView(nav);drawerPanel.addView(navScroll,new LinearLayout.LayoutParams(-1,0,1));navItem(nav,"00　终端首页",()->{closeDrawer();showHome(false);});navLabel(nav,"阅览室");navItem(nav,"01　项目档案",()->{closeDrawer();openLegacy("library");});navItem(nav,"02　基金会故事",()->{closeDrawer();openLegacy("stories");});navItem(nav,"03　评分最高",()->{closeDrawer();openLegacy("top");});navItem(nav,"中文分部 · 官网首页",()->{closeDrawer();openLegacy("wiki");});navLabel(nav,"站点 / CN-07");navItem(nav,"04　操作日志",()->{closeDrawer();openLegacy("logs");});navItem(nav,alert?"05　解除警报":"05　警报演练",()->{alert=!alert;prefs.edit().putBoolean("alert",alert).apply();closeDrawer();showHome(false);});navItem(nav,"断开连接",()->{closeDrawer();entered=false;showGate();});
        LinearLayout dock=new LinearLayout(this);dock.setGravity(Gravity.CENTER_VERTICAL);dock.setPadding(0,dp(9),0,dp(4));View dr=new View(this);dr.setBackgroundColor(edge());drawerPanel.addView(dr,new LinearLayout.LayoutParams(-1,dp(1)));Button settings=plain("⚙　设置",15);dock.addView(settings,new LinearLayout.LayoutParams(0,dp(48),1));settings.setOnClickListener(v->{closeDrawer();showSettings();});Button user=plain("◉　研究员 07",14);dock.addView(user);user.setOnClickListener(v->{closeDrawer();openLegacy("profile");});drawerPanel.addView(dock);close.setOnClickListener(v->closeDrawer());frame.setOnClickListener(v->{if(v==frame)closeDrawer();});drawerDialog.setContentView(frame);Window w=drawerDialog.getWindow();if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(-1,-1);w.setGravity(Gravity.TOP|Gravity.START);w.addFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND);WindowManager.LayoutParams a=w.getAttributes();a.dimAmount=.38f;w.setAttributes(a);}drawerDialog.show();w.setLayout(-1,-1);drawerPanel.setTranslationX(-drawerPanel.getWidth()-dp(340));drawerPanel.post(()->{drawerPanel.setTranslationX(-drawerPanel.getWidth()-dp(4));if(motion)drawerPanel.animate().translationX(0).setDuration(390).setInterpolator(new PathInterpolator(.16f,1f,.3f,1f)).start();else drawerPanel.setTranslationX(0);});}
    private void closeDrawer(){if(drawerDialog==null||!drawerDialog.isShowing())return;if(!motion){drawerDialog.dismiss();return;}drawerPanel.animate().translationX(-drawerPanel.getWidth()-dp(8)).setDuration(195).setInterpolator(new PathInterpolator(.55f,.02f,.84f,.42f)).withEndAction(()->{if(drawerDialog!=null)drawerDialog.dismiss();}).start();}
    private void navLabel(LinearLayout nav,String s){TextView t=text(s,11,muted());t.setLetterSpacing(.17f);t.setPadding(dp(8),dp(18),0,dp(5));nav.addView(t);}
    private void navItem(LinearLayout nav,String s,Runnable action){Button b=plain(s,15);b.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);b.setPadding(dp(8),0,dp(8),0);View line=new View(this);line.setBackgroundColor(edge());LinearLayout row=new LinearLayout(this);row.setOrientation(LinearLayout.VERTICAL);row.addView(b,new LinearLayout.LayoutParams(-1,dp(48)));row.addView(line,new LinearLayout.LayoutParams(-1,dp(1)));nav.addView(row);b.setOnClickListener(v->action.run());}
    private final class AlarmLayer extends View {
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        AlarmLayer(){super(NativeHomeActivity.this);setClickable(false);setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
        @Override protected void onDraw(Canvas canvas){
            super.onDraw(canvas);float w=getWidth(),h=getHeight(),cx=w*.5f,cy=h*.5f;float reach=(float)Math.hypot(w,h);int[] shade={0x00000000,0x12000000,0x65000000,0xbb000000};float[] stops={0f,.48f,.78f,1f};
            paint.setShader(new android.graphics.RadialGradient(cx,cy,reach,shade,stops,android.graphics.Shader.TileMode.CLAMP));canvas.drawRect(0,0,w,h,paint);paint.setShader(null);
            float bx=w-dp(35),by=dp(83);float angle=(android.os.SystemClock.elapsedRealtime()%6000L)*.06f+104f;canvas.save();canvas.translate(bx,by);canvas.rotate(angle);
            paint.setShader(new android.graphics.RadialGradient(0,0,reach,new int[]{0x31ff4f43,0x20ff4438,0x00ff4438},new float[]{0f,.55f,1f},android.graphics.Shader.TileMode.CLAMP));
            Path beam=new Path();beam.moveTo(0,0);beam.lineTo(reach,(float)(-Math.tan(Math.toRadians(22))*reach));beam.lineTo(reach,(float)(Math.tan(Math.toRadians(22))*reach));beam.close();canvas.drawPath(beam,paint);paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1));paint.setColor(0xbfff746b);canvas.drawCircle(0,0,dp(15),paint);paint.setStyle(android.graphics.Paint.Style.FILL);paint.setColor(0xffff655a);canvas.drawCircle(0,0,dp(5),paint);paint.setColor(0x55ff655a);canvas.drawCircle(0,0,dp(10),paint);canvas.restore();postInvalidateDelayed(50);
        }
    }

    private void showSettings(){current="settings";clear();Button back=plain("← 返回首页",14);back.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);back.setOnClickListener(v->showHome(false));content.addView(back);TextView title=text("终端设置",22,0xffedf1ef);title.setPadding(0,dp(22),0,dp(12));content.addView(title);section("界面主题色","");String[][] colors={{"green","墨绿"},{"blue","深蓝"},{"gold","琥珀"},{"gray","石墨"}};for(String[] x:colors){Button b=terminalButton(x[1]+(theme.equals(x[0])?"　✓":""),false);LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(48));lp.topMargin=dp(8);content.addView(b,lp);b.setOnClickListener(v->{theme=x[0];prefs.edit().putString("theme",theme).apply();root.setBackgroundColor(bg());getWindow().setNavigationBarColor(bg());showSettings();});}section("演练状态","");Button al=terminalButton(alert?"解除警报演练":"警报演练",false);LinearLayout.LayoutParams alP=new LinearLayout.LayoutParams(-1,dp(48));alP.topMargin=dp(8);content.addView(al,alP);al.setOnClickListener(v->{alert=!alert;prefs.edit().putBoolean("alert",alert).apply();root.setBackgroundColor(bg());showSettings();});section("界面动画","");Button mo=terminalButton(motion?"动画：开启":"动画：关闭",false);content.addView(mo);mo.setOnClickListener(v->{motion=!motion;prefs.edit().putBoolean("motion",motion).apply();showSettings();});}
    private void openLegacy(String route){Intent i=new Intent(this,OnlineActivity.class);i.putExtra("native_theme",theme);i.putExtra("native_alert",alert);i.putExtra("native_route",route);startActivity(i);}
    private final class Logo extends View{private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);Logo(){super(NativeHomeActivity.this);setLayerType(View.LAYER_TYPE_SOFTWARE,null);}protected void onDraw(Canvas c){super.onDraw(c);float s=Math.min(getWidth(),getHeight())/1080f;c.save();c.translate((getWidth()-1080*s)/2,(getHeight()-1080*s)/2);c.scale(s,s);p.setColor(0xffffffff);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(34);c.drawCircle(540,540,360,p);p.setStyle(Paint.Style.FILL);c.drawCircle(540,540,23,p);p.setStrokeWidth(28);Path a=new Path();a.moveTo(540,150);a.lineTo(540,380);a.moveTo(470,280);a.lineTo(540,380);a.lineTo(610,280);a.moveTo(205,700);a.lineTo(390,590);a.lineTo(340,520);a.lineTo(500,540);a.moveTo(875,700);a.lineTo(690,590);a.lineTo(740,520);a.lineTo(580,540);p.setStyle(Paint.Style.STROKE);c.drawPath(a,p);p.setStyle(Paint.Style.FILL);c.restore();}}
    @Override protected void onResume(){super.onResume();if(prefs!=null){theme=prefs.getString("theme",theme);alert=prefs.getBoolean("alert",alert);motion=prefs.getBoolean("motion",motion);if(root!=null){root.setBackgroundColor(bg());getWindow().setNavigationBarColor(bg());}}}
    @Override public void onBackPressed(){if(drawerDialog!=null&&drawerDialog.isShowing()){closeDrawer();return;}if("settings".equals(current)){showHome(false);return;}super.onBackPressed();}
}
