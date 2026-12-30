package cn.badwor.scip;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import java.util.LinkedHashMap;
import java.util.Map;

/** Native first-stage shell. Existing archive/reader screens remain available during migration. */
public final class NativeHomeActivity extends Activity {
    private static final String PREF="native_shell";
    private SharedPreferences prefs;
    private LinearLayout root,content,header;
    private String page="home";
    private String theme="green";
    private boolean alert;
    private final Map<String,Button> themeButtons=new LinkedHashMap<>();

    @Override public void onCreate(Bundle state){super.onCreate(state);prefs=getSharedPreferences(PREF,MODE_PRIVATE);theme=prefs.getString("theme","green");alert=prefs.getBoolean("alert",false);render();}
    private int bg(){return alert?0xff000000:"blue".equals(theme)?0xff09131f:"gold".equals(theme)?0xff18140e:"gray".equals(theme)?0xff101115:0xff081310;}
    private int ink(){return alert?0xffff998a:"blue".equals(theme)?0xff96d5ff:"gold".equals(theme)?0xffffd28b:"gray".equals(theme)?0xffe9e9ed:0xff9ef2c6;}
    private int edge(){return alert?0xff66332f:"blue".equals(theme)?0xff304f69:"gold".equals(theme)?0xff655334:"gray".equals(theme)?0xff474952:0xff34574a;}
    private int panel(){return alert?0xff100c0c:"blue".equals(theme)?0xff102338:"gold".equals(theme)?0xff292217:"gray".equals(theme)?0xff202127:0xff10231d;}
    private GradientDrawable shape(int color,int stroke){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(6));d.setStroke(dp(1),stroke);return d;}
    private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private TextView text(String s,int size,int color){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);return t;}
    private void render(){
        root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setBackgroundColor(bg());root.setPadding(dp(22),dp(12),dp(22),dp(16));
        header=new LinearLayout(this);header.setGravity(Gravity.CENTER_VERTICAL);header.setPadding(0,dp(4),0,dp(12));
        TextView brand=text("SCiP-NET / CN-07",13,ink());brand.setTypeface(Typeface.MONOSPACE);header.addView(brand,new LinearLayout.LayoutParams(0,-2,1));
        Button settings=button("⚙",false);settings.setContentDescription("打开原生设置");settings.setOnClickListener(v->show("settings"));header.addView(settings,new LinearLayout.LayoutParams(dp(48),dp(44)));
        root.addView(header);
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);content=new LinearLayout(this);content.setOrientation(LinearLayout.VERTICAL);content.setPadding(0,dp(8),0,dp(10));scroll.addView(content);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        TextView foot=text("非官方 · CN-07",12,0xff9ab4a8);foot.setGravity(Gravity.CENTER);root.addView(foot,new LinearLayout.LayoutParams(-1,dp(30)));
        setContentView(root);show(page);
    }
    private Button button(String label,boolean filled){Button b=new Button(this);b.setAllCaps(false);b.setText(label);b.setTextSize(15);b.setTextColor(filled?bg():ink());b.setMinHeight(dp(48));b.setBackground(shape(filled?ink():panel(),edge()));return b;}
    private void section(String title){TextView t=text(title,13,ink());t.setTypeface(Typeface.MONOSPACE);t.setPadding(0,dp(20),0,dp(8));content.addView(t);}
    private void card(String title,String subtitle,Runnable action){LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setPadding(dp(16),dp(14),dp(16),dp(14));box.setBackground(shape(panel(),edge()));TextView h=text(title,19,0xffedf1ef);TextView s=text(subtitle,13,0xff9ab4a8);s.setPadding(0,dp(5),0,0);box.addView(h);box.addView(s);box.setClickable(true);box.setOnClickListener(v->action.run());LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.bottomMargin=dp(10);content.addView(box,lp);}
    private void show(String target){page=target;content.removeAllViews();themeButtons.clear();if("settings".equals(target)){settingsPage();return;}homePage();}
    private void homePage(){
        TextView title=text("SCP 基金会终端",28,0xffedf1ef);title.setGravity(Gravity.CENTER);title.setPadding(0,dp(34),0,dp(8));content.addView(title);
        TextView motto=text("控制 · 收容 · 保护",14,ink());motto.setGravity(Gravity.CENTER);content.addView(motto);
        TextView hint=text("本站地下三层已于一九九七年封闭。\n如电梯在该层停靠，请勿为他人留门。",14,0xff9ab4a8);hint.setGravity(Gravity.CENTER);hint.setLineSpacing(dp(6),1);hint.setPadding(0,dp(16),0,dp(28));content.addView(hint);
        section("原生入口 / NATIVE");
        card("项目档案","在线目录与 SCP 档案阅读",()->openLegacy("library"));
        card("基金会故事","故事索引与档案阅览室",()->openLegacy("stories"));
        card("评分最高","评分索引与排行",()->openLegacy("top"));
        card("人员档案","工作证与人员资料",()->openLegacy("profile"));
        Button alarm=button(alert?"解除警报演练":"启动警报演练",!alert);alarm.setOnClickListener(v->{alert=!alert;prefs.edit().putBoolean("alert",alert).apply();render();});LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(8);content.addView(alarm,lp);
        TextView note=text("原生首页与设置已接入。档案目录和阅读页正在分阶段迁移，当前由兼容阅读模块承载。",12,0xff9ab4a8);note.setPadding(0,dp(18),0,0);content.addView(note);
    }
    private void settingsPage(){
        Button back=button("← 返回终端首页",false);back.setOnClickListener(v->show("home"));content.addView(back);
        TextView title=text("终端设置",25,0xffedf1ef);title.setPadding(0,dp(24),0,dp(14));content.addView(title);
        section("界面主题色");String[][] themes={{"green","墨绿"},{"blue","深蓝"},{"gold","琥珀"},{"gray","石墨"}};
        for(String[] pair:themes){Button b=button(pair[1]+("green".equals(theme)?"":""),false);b.setText(pair[1]+(pair[0].equals(theme)?"  ✓":""));b.setOnClickListener(v->{theme=pair[0];prefs.edit().putString("theme",theme).apply();show("settings");});LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.bottomMargin=dp(8);content.addView(b,lp);themeButtons.put(pair[0],b);}
        section("演练状态");Button a=button(alert?"解除警报演练":"开启警报演练",alert);a.setOnClickListener(v->{alert=!alert;prefs.edit().putBoolean("alert",alert).apply();show("settings");});content.addView(a);
        TextView info=text("主题与警报状态保存在本机。旧版档案阅读模块会在打开时读取这些设置。",13,0xff9ab4a8);info.setPadding(0,dp(14),0,0);content.addView(info);
    }
    private void openLegacy(String route){Intent i=new Intent(this,OnlineActivity.class);i.putExtra("native_theme",theme);i.putExtra("native_alert",alert);i.putExtra("native_route",route);startActivity(i);}
    @Override protected void onResume(){super.onResume();if(prefs!=null){theme=prefs.getString("theme",theme);alert=prefs.getBoolean("alert",alert);if(root!=null)render();}}
}
