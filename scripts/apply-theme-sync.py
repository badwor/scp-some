from pathlib import Path
root=Path('.')
# Keep the stable Java route helper unique (previous automated migration duplicated it once).
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
sig='    boolean terminalNavigation(WebView w,WebResourceRequest r){'
positions=[]; start=0
while True:
    i=s.find(sig,start)
    if i<0: break
    positions.append(i); start=i+len(sig)
for i in reversed(positions[1:]):
    depth=0; end=None
    for j in range(s.find('{',i),len(s)):
        if s[j]=='{': depth+=1
        elif s[j]=='}':
            depth-=1
            if depth==0:
                end=j+1
                while end<len(s) and s[end] in ' \\t\\r\\n': end+=1
                break
    if end is None: raise SystemExit('Unbalanced terminalNavigation method')
    s=s[:i]+s[end:]
main.write_text(s)

p=root/'app/src/main/java/cn/badwor/scip/NativeHomeActivity.java'
t=p.read_text()
# Restore original placement/order of signal labels and use real blur, not merely a glow shadow.
def replace_method(src, signature, replacement):
    i=src.index(signature); brace=src.index('{',i); depth=0
    for j in range(brace,len(src)):
        if src[j]=='{': depth+=1
        elif src[j]=='}':
            depth-=1
            if depth==0:return src[:i]+replacement+src[j+1:]
    raise SystemExit('Unbalanced method '+signature)
code='''    private void codeTransition(){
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
'''
t=replace_method(t,'    private void codeTransition(){',code)
# Add a rotating broad red sweep, warning light and corner vignette over the whole terminal during drills.
old='''        if(alert){TextView warning=text("▲ 演练中 / 模拟收容失效，请撤离 B 区",13,ink());warning.setPadding(dp(10),dp(10),dp(10),dp(10));warning.setBackgroundColor(0x18ffffff);content.addView(warning,0);}
        if(code)codeTransition();else animateRows(content,30,42);'''
new='''        if(alert){TextView warning=text("▲ 演练中 / 模拟收容失效，请撤离 B 区",13,ink());warning.setPadding(dp(10),dp(10),dp(10),dp(10));warning.setBackgroundColor(0x18ffffff);content.addView(warning,0);root.addView(new AlarmLayer(),new FrameLayout.LayoutParams(-1,-1));}
        if(code)codeTransition();else animateRows(content,30,42);'''
if old not in t: raise SystemExit('home alarm insertion point missing')
t=t.replace(old,new,1)
# Insert the alert drawing view before settings; its view is click-through and redraws at a restrained 6-second rotation.
marker='    private void showSettings(){'
alarm='''    private final class AlarmLayer extends View {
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

'''
if 'private final class AlarmLayer extends View' not in t:t=t.replace(marker,alarm+marker,1)
p.write_text(t)
# Increment version for this corrected native motion/alarm implementation.
g=root/'app/build.gradle'; gradle=g.read_text().replace('versionCode 118','versionCode 119').replace("versionName '0.9.28'","versionName '0.9.29'"); g.write_text(gradle)
