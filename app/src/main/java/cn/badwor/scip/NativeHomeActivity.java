package cn.badwor.scip;

import android.app.Activity;
import android.app.Dialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.view.animation.DecelerateInterpolator;
import android.widget.*;
import java.util.LinkedHashMap;
import java.util.Map;

/** Native implementation of the existing CN-07 terminal shell; layout is deliberately kept close to the original. */
public final class NativeHomeActivity extends Activity {
    private static final String PREF="native_shell";
    private SharedPreferences prefs;
    private FrameLayout stage;
    private LinearLayout page,body;
    private ScrollView scroll;
    private String theme="green",screen="home";
    private boolean alert,drawerOpen;
    private int dp(float n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
    private int bg(){return alert?0xff000000:"blue".equals(theme)?0xff09131f:"gold".equals(theme)?0xff18140e:"gray".equals(theme)?0xff101115:0xff081310;}
    private int ink(){return alert?0xffff998a:"blue".equals(theme)?0xff96d5ff:"gold".equals(theme)?0xffffd28b:"gray".equals(theme)?0xffe9e9ed:0xff9ef2c6;}
    private int edge(){return alert?0xff66332f:"blue".equals(theme)?0xff304f69:"gold".equals(theme)?0xff655334:"gray".equals(theme)?0xff474952:0xff34574a;}
    private int panel(){return alert?0xff100c0c:"blue".equals(theme)?0xff102338:"gold".equals(theme)?0xff292217:"gray".equals(theme)?0xff202127:0xff10231d;}
    @Override public void onCreate(Bundle b){super.onCreate(b);prefs=getSharedPreferences(PREF,MODE_PRIVATE);theme=prefs.getString("theme","green");alert=prefs.getBoolean("alert",false);getWindow().setStatusBarColor(0xff000000);getWindow().setNavigationBarColor(bg());home(true);}
    private GradientDrawable shape(int c,int stroke,int radius){GradientDrawable d=new GradientDrawable();d.setColor(c);d.setCornerRadius(dp(radius));d.setStroke(dp(1),stroke);return d;}
    private TextView label(String s,float size,int color){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);t.setIncludeFontPadding(true);return t;}
    private Button button(String s,boolean plain){Button b=new Button(this);b.setAllCaps(false);b.setText(s);b.setTextSize(14);b.setTextColor(ink());b.setMinHeight(dp(44));b.setPadding(dp(10),0,dp(10),0);b.setBackground(plain?transparent():shape(panel(),edge(),4));return b;}
    private android.graphics.drawable.Drawable transparent(){GradientDrawable d=new GradientDrawable();d.setColor(0x00000000);return d;}
    private void frame(String title,boolean home){
        stage=new FrameLayout(this);stage.setBackgroundColor(bg());page=new LinearLayout(this);page.setOrientation(LinearLayout.VERTICAL);page.setPadding(dp(18),0,dp(18),0);stage.addView(page,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout head=new LinearLayout(this);head.setGravity(Gravity.CENTER_VERTICAL);head.setPadding(0,dp(7),0,dp(7));head.setMinimumHeight(dp(58));
        Button menu=button("☰",true);menu.setTextSize(23);menu.setOnClickListener(v->drawer());head.addView(menu,new LinearLayout.LayoutParams(dp(46),dp(46)));
        TextView h=label("SCiP-NET / CN-07",12,ink());head.addView(h,new LinearLayout.LayoutParams(0,-2,1));TextView time=label("12:00",12,0xff9ab4a8);head.addView(time);page.addView(head);
        View rule=new View(this);rule.setBackgroundColor(edge());page.addView(rule,new LinearLayout.LayoutParams(-1,dp(1)));
        scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.setVerticalScrollBarEnabled(false);body=new LinearLayout(this);body.setOrientation(LinearLayout.VERTICAL);body.setPadding(dp(0),dp(8),dp(0),dp(52));scroll.addView(body);page.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        TextView foot=label("非官方 · CN-07                                      BUILD / 02",11,0xff9ab4a8);foot.setGravity(Gravity.CENTER_VERTICAL);page.addView(foot,new LinearLayout.LayoutParams(-1,dp(34)));
        setContentView(stage);screen=title;
    }
    private void home(boolean first){frame("home",true);page.setPadding(dp(18),0,dp(18),0);
        LinearLayout intro=new LinearLayout(this);intro.setOrientation(LinearLayout.VERTICAL);intro.setGravity(Gravity.CENTER);intro.setPadding(0,dp(42),0,dp(30));
        TextView mark=label("SCP",56,0xffedf1ef);mark.setTypeface(Typeface.create("sans-serif-light",Typeface.NORMAL));mark.setLetterSpacing(.08f);intro.addView(mark);
        TextView motto=label("控制 · 收容 · 保护",15,ink());motto.setLetterSpacing(.18f);LinearLayout.LayoutParams mp=new LinearLayout.LayoutParams(-2,-2);mp.topMargin=dp(8);intro.addView(motto,mp);
        TextView copy=label("本站地下三层已于一九九七年封闭。\n如电梯在该层停靠，请勿为他人留门。",13,0xff9ab4a8);copy.setGravity(Gravity.CENTER);copy.setLineSpacing(dp(5),1);LinearLayout.LayoutParams cp=new LinearLayout.LayoutParams(-1,-2);cp.topMargin=dp(22);intro.addView(copy,cp);body.addView(intro);
        feed("终端新文","本地原创","交班簿","DEMO-004 / EUCLID","交班簿须留在一楼值班室。夜班人员应逐项核对当日记录。",()->openLegacy("library"));
        feed("随机摘录","换一篇 ↻","下行列车","DEMO-003 / KETER","列车在没有铺设轨道的隧道内运行。车窗外可见本站在不同季节的景象。",()->openLegacy("library"));
        section("最近调阅");line("尚无近期调阅记录");section("内部通讯");line("站点主管办公室　·　关于地下三层电梯停靠");section("站点状态");line(alert?"▲ 演练中　/　收容系统模拟失效":"● 正常运行　/　收容系统在线");
        if(alert){AlarmOverlay overlay=new AlarmOverlay();stage.addView(overlay,new FrameLayout.LayoutParams(-1,-1));}
        if(first){TextView splash=label("│  SCP CODE  │",25,ink());splash.setGravity(Gravity.CENTER);splash.setBackgroundColor(bg());FrameLayout.LayoutParams sp=new FrameLayout.LayoutParams(-1,-1);stage.addView(splash,sp);splash.setScaleX(1.12f);splash.setScaleY(1.12f);splash.setAlpha(.25f);splash.animate().alpha(0).scaleX(.76f).scaleY(.76f).setDuration(520).setInterpolator(new DecelerateInterpolator()).withEndAction(()->stage.removeView(splash)).start();}
    }
    private void feed(String title,String action,String h,String sub,String excerpt,Runnable click){LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setPadding(dp(16),dp(8),dp(16),dp(14));box.setBackground(shape(panel(),edge(),4));LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);TextView t=label(title,13,ink());row.addView(t,new LinearLayout.LayoutParams(0,-2,1));row.addView(label(action,11,0xff9ab4a8));box.addView(row);View divider=new View(this);divider.setBackgroundColor(edge());LinearLayout.LayoutParams dl=new LinearLayout.LayoutParams(-1,dp(1));dl.topMargin=dp(5);box.addView(divider,dl);TextView heading=label(h,19,0xffedf1ef);heading.setPadding(0,dp(12),0,0);box.addView(heading);TextView metadata=label(sub,11,0xff9ab4a8);box.addView(metadata);TextView bodyText=label(excerpt,14,0xffedf1ef);bodyText.setLineSpacing(dp(4),1);bodyText.setPadding(0,dp(10),0,0);box.addView(bodyText);TextView read=label("阅读全文 →",13,ink());read.setPadding(0,dp(10),0,0);box.addView(read);box.setOnClickListener(v->click.run());LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.bottomMargin=dp(16);body.addView(box,lp);}
    private void section(String s){TextView t=label(s,13,ink());t.setLetterSpacing(.12f);t.setPadding(0,dp(14),0,dp(5));body.addView(t);View v=new View(this);v.setBackgroundColor(edge());body.addView(v,new LinearLayout.LayoutParams(-1,dp(1)));}
    private void line(String s){TextView t=label(s,13,0xffa8bcb2);t.setPadding(0,dp(12),0,dp(12));body.addView(t);}
    private void showSettings(){frame("settings",false);Button back=button("← 返回首页",true);back.setOnClickListener(v->home(false));body.addView(back);TextView title=label("终端设置",24,0xffedf1ef);title.setPadding(0,dp(24),0,dp(18));body.addView(title);section("界面主题色");String[][] values={{"green","墨绿"},{"blue","深蓝"},{"gold","琥珀"},{"gray","石墨"}};for(String[] x:values){Button b=button(x[1]+(theme.equals(x[0])?"　✓":""),false);LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(48));lp.bottomMargin=dp(8);body.addView(b,lp);b.setOnClickListener(v->{theme=x[0];prefs.edit().putString("theme",theme).apply();showSettings();});}section("演练状态");Button alarm=button(alert?"解除警报演练":"警报演练",false);body.addView(alarm);alarm.setOnClickListener(v->{alert=!alert;prefs.edit().putBoolean("alert",alert).apply();showSettings();});}
    private void drawer(){if(drawerOpen)return;drawerOpen=true;Dialog d=new Dialog(this);d.requestWindowFeature(Window.FEATURE_NO_TITLE);LinearLayout panelView=new LinearLayout(this);panelView.setOrientation(LinearLayout.VERTICAL);panelView.setPadding(dp(20),dp(18),dp(20),dp(16));panelView.setBackgroundColor(bg());TextView title=label("终端导航 / 02",12,ink());panelView.addView(title);String[] names={"00　终端首页","阅览室","01　项目档案","02　基金会故事","03　评分最高","站点 / CN-07","04　人员档案","05　警报演练"};for(String n:names){Button b=button(n,true);b.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);panelView.addView(b,new LinearLayout.LayoutParams(-1,dp(n.equals("阅览室")||n.startsWith("站点")?36:48)));b.setOnClickListener(v->{d.dismiss();if(n.contains("首页"))home(false);else if(n.contains("警报")){alert=!alert;prefs.edit().putBoolean("alert",alert).apply();home(false);}else if(n.contains("设置"))showSettings();else if(n.contains("人员"))openLegacy("profile");else if(n.contains("项目"))openLegacy("library");else if(n.contains("故事"))openLegacy("stories");else if(n.contains("评分"))openLegacy("top");});}d.setContentView(panelView);Window w=d.getWindow();if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(Math.min(getResources().getDisplayMetrics().widthPixels-dp(56),dp(330)),-1);w.setGravity(Gravity.START|Gravity.TOP);WindowManager.LayoutParams a=w.getAttributes();a.y=dp(28);w.setAttributes(a);}d.setOnDismissListener(x->drawerOpen=false);d.show();w.setLayout(Math.min(getResources().getDisplayMetrics().widthPixels-dp(56),dp(330)),-1);}
    private void openLegacy(String route){Intent i=new Intent(this,OnlineActivity.class);i.putExtra("native_theme",theme);i.putExtra("native_alert",alert);i.putExtra("native_route",route);startActivity(i);}
    private final class AlarmOverlay extends View{final Paint p=new Paint(3);AlarmOverlay(){super(NativeHomeActivity.this);setClickable(false);}protected void onDraw(Canvas c){super.onDraw(c);float w=getWidth(),h=getHeight();p.setColor(0x18ff4338);c.drawRect(0,0,w,h,p);float x=w-dp(32),y=dp(78);p.setColor(0x99ff5145);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(dp(1));c.drawCircle(x,y,dp(14),p);p.setStyle(Paint.Style.FILL);p.setColor(0x99ff5145);c.drawCircle(x,y,dp(5),p);p.setColor(0x18ff5145);c.save();c.rotate((System.currentTimeMillis()/30)%360,x,y);c.drawRect(x,y-dp(5),w,y+dp(5),p);c.restore();postInvalidateDelayed(60);}}
    @Override public void onBackPressed(){if(!"home".equals(screen))home(false);else super.onBackPressed();}
}
