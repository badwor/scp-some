package cn.badwor.scip;

import android.content.Context;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.PopupWindow;
import android.widget.TextView;

final class ReaderMenu {
    static int INK=0xff9ef2c6, EDGE=0xff34574a, BG=0xff10231d;
    static void applyTheme(int bg,int ink,int edge,int panel,boolean alert){INK=ink;EDGE=edge;BG=panel;}
    final Context context;
    final LinearLayout panel;
    final PopupWindow window;
    ReaderMenu(Context c){
        context=c;panel=new LinearLayout(c);panel.setOrientation(LinearLayout.VERTICAL);panel.setPadding(dp(12),dp(6),dp(12),dp(8));
        TextView title=new TextView(c);title.setText("SCiP-NET / 阅读控制");title.setTextColor(0xffa0b9ae);title.setTextSize(11);title.setLetterSpacing(.12f);title.setTypeface(Typeface.MONOSPACE);title.setPadding(dp(9),dp(10),dp(9),dp(9));panel.addView(title);
        View line=new View(c);line.setBackgroundColor(EDGE);panel.addView(line,new LinearLayout.LayoutParams(-1,dp(1)));
        window=new PopupWindow(panel,Math.min(dp(246),c.getResources().getDisplayMetrics().widthPixels-dp(32)),-2,true);
        window.setBackgroundDrawable(shape(0xff0d2018,dp(5),dp(1)));window.setOutsideTouchable(true);window.setElevation(dp(6));window.setAnimationStyle(0);
    }
    static GradientDrawable shape(int color,int corner,int width){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(corner);d.setStroke(width,EDGE);return d;}
    int dp(int n){return Math.round(n*context.getResources().getDisplayMetrics().density);}
    void add(String text,boolean enabled,Runnable action){
        Button b=new Button(context);b.setAllCaps(false);b.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);b.setText(text);b.setTextSize(14);b.setTextColor(enabled?INK:0xff72897e);b.setEnabled(enabled);b.setPadding(dp(9),0,dp(9),0);
        b.setBackground(new android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(0x329ef2c6),null,shape(0xff10231d,dp(3),0)));
        panel.addView(b,new LinearLayout.LayoutParams(-1,dp(46)));b.setOnClickListener(v->{window.dismiss();action.run();});
    }
    void show(View anchor){window.showAsDropDown(anchor,0,-anchor.getHeight()-dp(8)-measure(),Gravity.END);}
    int measure(){panel.measure(View.MeasureSpec.makeMeasureSpec(window.getWidth(),View.MeasureSpec.EXACTLY),View.MeasureSpec.makeMeasureSpec(0,View.MeasureSpec.UNSPECIFIED));return panel.getMeasuredHeight()+dp(2);}
}
