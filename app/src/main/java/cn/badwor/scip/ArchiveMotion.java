package cn.badwor.scip;

import android.animation.ArgbEvaluator;
import android.animation.ValueAnimator;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.*;
import android.os.Build;
import android.os.SystemClock;
import android.view.View;
import android.view.animation.DecelerateInterpolator;
import android.widget.*;

final class ArchiveMotion extends LinearLayout {
    static final int INK=0xff9ef2c6;
    final LinearLayout box;
    final ProgressBar progress;
    final TextView word;
    final View icon;
    final ArgbEvaluator colors=new ArgbEvaluator();
    long began;
    int epoch, ink=INK;
    boolean open, finishing;
    ValueAnimator anim;
    ArchiveMotion(Context c){
        super(c);setGravity(android.view.Gravity.CENTER);setBackgroundColor(0xff081310);setClickable(true);setFocusable(true);setFocusableInTouchMode(true);setVisibility(GONE);
        box=new LinearLayout(c);box.setGravity(android.view.Gravity.CENTER);box.setOrientation(VERTICAL);box.setPadding(dp(28),0,dp(28),0);
        addView(box,new LayoutParams(Math.min(dp(350),getResources().getDisplayMetrics().widthPixels),-2));
        LinearLayout title=new LinearLayout(c);title.setGravity(android.view.Gravity.CENTER);
        word=new TextView(c);word.setText("LOCK");word.setTextSize(36);word.setLetterSpacing(.23f);word.setTypeface(Typeface.MONOSPACE,Typeface.BOLD);word.setTextColor(INK);title.addView(word);
        icon=new View(c){final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);@Override protected void onDraw(Canvas canvas){
            super.onDraw(canvas);canvas.save();canvas.scale(getWidth()/32f,getHeight()/32f);p.setColor(ink);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.7f);p.setStrokeCap(Paint.Cap.ROUND);
            canvas.drawRoundRect(6,14,26,29,3,3,p);
            if(open){canvas.drawArc(10,1,22,17,180,180,false,p);canvas.drawLine(10,9,10,14,p);canvas.drawLine(22,9,22,10,p);}
            else{canvas.drawArc(10,3,22,19,180,180,false,p);canvas.drawLine(10,11,10,14,p);canvas.drawLine(22,11,22,14,p);}
            canvas.drawCircle(16,21,1.2f,p);canvas.restore();
        }};
        LayoutParams iconParams=new LayoutParams(dp(28),dp(28));iconParams.leftMargin=dp(8);title.addView(icon,iconParams);box.addView(title);
        LinearLayout row=new LinearLayout(c);row.setGravity(android.view.Gravity.CENTER);LayoutParams line=new LayoutParams(-2,-2);line.topMargin=dp(20);box.addView(row,line);
        TextView label=new TextView(c);label.setText("权限调取…");label.setTextColor(0xffb7d1c5);label.setTextSize(13);row.addView(label);
        progress=new ProgressBar(c,null,android.R.attr.progressBarStyleHorizontal);progress.setProgressTintList(ColorStateList.valueOf(INK));progress.setMax(100);
        LayoutParams track=new LayoutParams(dp(118),dp(3));track.leftMargin=dp(10);row.addView(progress,track);
        setContentDescription("权限调取中，点击跳过动画");setOnClickListener(v->cancel());
    }
    int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    void blur(float radius){if(Build.VERSION.SDK_INT>=31)box.setRenderEffect(radius>.5f?RenderEffect.createBlurEffect(radius,radius,Shader.TileMode.CLAMP):null);}
    void glow(float radius,int color){word.setShadowLayer(radius,0,0,color);}
    void tint(int color){ink=color;word.setTextColor(color);if(color==Color.WHITE)glow(dp(5),0xffffffff);else glow(0,0);icon.invalidate();}
    void applyTheme(int bg,int color,int edge,boolean alert){setBackgroundColor(bg);ink=color;word.setTextColor(color);progress.setProgressTintList(ColorStateList.valueOf(color));icon.invalidate();}
    void start(){
        cancel();began=SystemClock.uptimeMillis();open=false;word.setText("LOCK");tint(INK);setContentDescription("权限调取中，点击跳过动画");
        setVisibility(VISIBLE);bringToFront();requestFocus();glow(0,0);box.setScaleX(.78f);box.setScaleY(.78f);box.setAlpha(.24f);progress.setProgress(3);blur(dp(7));
        anim=ValueAnimator.ofFloat(0,1);anim.setDuration(300);anim.setInterpolator(new DecelerateInterpolator());anim.addUpdateListener(a->{float f=(float)a.getAnimatedValue();box.setAlpha(.24f+.76f*f);box.setScaleX(.78f+.22f*f);box.setScaleY(.78f+.22f*f);blur(dp(7)*(1-f));});anim.start();
    }
    boolean active(){return getVisibility()==VISIBLE;}
    void loading(int p){if(active()&&!finishing)progress.setProgress(Math.max(progress.getProgress(),Math.min(88,p*88/100)),true);}
    void finish(){finish(()->{});}
    void finish(Runnable reveal){
        if(!active()){reveal.run();return;}
        if(finishing)return;
        finishing=true;final int t=epoch;
        final long duration=Math.max(120,430-(SystemClock.uptimeMillis()-began));
        progress.setProgress(100,true);
        postDelayed(()->{
            if(t!=epoch)return;
            if(anim!=null)anim.cancel();
            box.setAlpha(1);box.setScaleX(1);box.setScaleY(1);blur(0);progress.setProgress(100,false);
            tint(Color.WHITE);glow(dp(10),0xffffffff);
            postDelayed(()->{
                if(t!=epoch)return;
                word.setText("LOCKED");open=true;icon.invalidate();setContentDescription("档案已就绪，点击跳过动画");
                anim=ValueAnimator.ofFloat(0,1);anim.setDuration(180);anim.addUpdateListener(a->{float f=(float)a.getAnimatedValue();tint((int)colors.evaluate(f,Color.WHITE,INK));glow(dp(10)*(1-f)+dp(3)*f,Color.argb((int)(255*(1-f)+120*f),158,242,198));});anim.start();
            },65);
            postDelayed(()->{
                if(t!=epoch)return;
                // Start the type-in during the crossfade so the last title trace meets the first lines.
                reveal.run();
                if(t!=epoch)return;
                anim=ValueAnimator.ofFloat(0,1);anim.setDuration(300);anim.setInterpolator(new DecelerateInterpolator());
                anim.addUpdateListener(a->{float f=(float)a.getAnimatedValue();setAlpha(1-f);blur(dp(8)*f);box.setScaleX(1-.06f*f);box.setScaleY(1-.06f*f);});anim.start();
                postDelayed(()->{if(t==epoch)cancel();},320);
            },365);
        },duration);
    }
    void cancel(){epoch++;finishing=false;if(anim!=null){anim.cancel();anim=null;}setVisibility(GONE);setAlpha(1);blur(0);glow(0,0);}
}
