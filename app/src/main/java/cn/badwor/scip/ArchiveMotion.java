package cn.badwor.scip;

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.*;
import android.os.Build;
import android.os.SystemClock;
import android.view.View;
import android.view.animation.DecelerateInterpolator;
import android.widget.*;
import android.content.res.ColorStateList;

final class ArchiveMotion extends LinearLayout {
    final LinearLayout box;
    final ProgressBar progress;
    long began;
    int epoch;
    ValueAnimator anim;
    ArchiveMotion(Context c){
        super(c);setGravity(android.view.Gravity.CENTER);setBackgroundColor(0xff081310);setClickable(true);setVisibility(GONE);
        box=new LinearLayout(c);box.setGravity(android.view.Gravity.CENTER);box.setOrientation(VERTICAL);box.setPadding(dp(28),0,dp(28),0);
        addView(box,new LayoutParams(Math.min(dp(350),getResources().getDisplayMetrics().widthPixels),-2));
        LinearLayout title=new LinearLayout(c);title.setGravity(android.view.Gravity.CENTER);
        TextView word=new TextView(c);word.setText("LOCK");word.setTextSize(36);word.setLetterSpacing(.23f);word.setTypeface(Typeface.MONOSPACE,Typeface.BOLD);word.setTextColor(0xff9ef2c6);title.addView(word);
        View lock=new View(c){final Paint p=new Paint(3);@Override protected void onDraw(Canvas canvas){super.onDraw(canvas);canvas.save();canvas.scale(getWidth()/32f,getHeight()/32f);p.setColor(0xff9ef2c6);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.7f);canvas.drawRoundRect(6,14,26,29,3,3,p);canvas.drawArc(10,3,22,19,180,180,false,p);canvas.drawLine(10,11,10,14,p);canvas.drawLine(22,11,22,14,p);canvas.drawCircle(16,21,1.2f,p);canvas.restore();}};
        LayoutParams icon=new LayoutParams(dp(28),dp(28));icon.leftMargin=dp(8);title.addView(lock,icon);box.addView(title);
        LinearLayout row=new LinearLayout(c);row.setGravity(android.view.Gravity.CENTER_VERTICAL);LayoutParams line=new LayoutParams(-1,-2);line.topMargin=dp(20);box.addView(row,line);
        TextView label=new TextView(c);label.setText("权限调取…");label.setTextColor(0xffb7d1c5);label.setTextSize(13);row.addView(label);
        progress=new ProgressBar(c,null,android.R.attr.progressBarStyleHorizontal);progress.setProgressTintList(ColorStateList.valueOf(0xff9ef2c6));progress.setMax(100);
        LayoutParams track=new LayoutParams(0,dp(4),1);track.leftMargin=dp(12);row.addView(progress,track);
        setContentDescription("权限调取中，点击跳过动画");
    }
    int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    void blur(float radius){if(Build.VERSION.SDK_INT>=31)box.setRenderEffect(radius>.5f?RenderEffect.createBlurEffect(radius,radius,Shader.TileMode.CLAMP):null);}
    void start(){cancel();began=SystemClock.uptimeMillis();setVisibility(VISIBLE);bringToFront();box.setScaleX(1.18f);box.setScaleY(1.18f);box.setAlpha(.24f);progress.setProgress(3);blur(dp(7));
        anim=ValueAnimator.ofFloat(0,1);anim.setDuration(300);anim.setInterpolator(new DecelerateInterpolator());anim.addUpdateListener(a->{float f=(float)a.getAnimatedValue();box.setAlpha(.24f+.76f*f);box.setScaleX(1.18f-.18f*f);box.setScaleY(1.18f-.18f*f);blur(dp(7)*(1-f));});anim.start();
    }
    boolean active(){return getVisibility()==VISIBLE;}
    void loading(int p){if(active())progress.setProgress(Math.max(progress.getProgress(),Math.min(88,p*88/100)),true);}
    void finish(){finish(()->{});}
    void finish(Runnable reveal){if(!active()){reveal.run();return;}int t=++epoch;progress.setProgress(100,true);
        postDelayed(()->{if(t!=epoch)return;if(anim!=null)anim.cancel();reveal.run();anim=ValueAnimator.ofFloat(0,1);anim.setDuration(180);anim.addUpdateListener(a->{float f=(float)a.getAnimatedValue();setAlpha(1-f);blur(dp(8)*f);box.setScaleX(1-.08f*f);box.setScaleY(1-.08f*f);});anim.start();postDelayed(()->{if(t==epoch)cancel();},200);},Math.max(65,480-(SystemClock.uptimeMillis()-began)));}
    void cancel(){epoch++;if(anim!=null){anim.cancel();anim=null;}setVisibility(GONE);setAlpha(1);blur(0);}
}
