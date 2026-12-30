from pathlib import Path

motion=Path('app/src/main/java/cn/badwor/scip/ArchiveMotion.java')
s=motion.read_text(encoding='utf-8')
s=s.replace('setGravity(android.view.Gravity.CENTER);setBackgroundColor(0xff081310);setClickable(true);setVisibility(GONE);','setGravity(android.view.Gravity.CENTER);setBackgroundColor(0xff081310);setClickable(true);setFocusable(true);setFocusableInTouchMode(true);setVisibility(GONE);')
s=s.replace('LinearLayout row=new LinearLayout(c);row.setGravity(android.view.Gravity.CENTER_VERTICAL);LayoutParams line=new LayoutParams(-1,-2);line.topMargin=dp(20);box.addView(row,line);','LinearLayout row=new LinearLayout(c);row.setGravity(android.view.Gravity.CENTER);LayoutParams line=new LayoutParams(-2,-2);line.topMargin=dp(20);box.addView(row,line);')
s=s.replace('LayoutParams track=new LayoutParams(0,dp(4),1);track.leftMargin=dp(12);row.addView(progress,track);','LayoutParams track=new LayoutParams(dp(118),dp(3));track.leftMargin=dp(10);row.addView(progress,track);')
s=s.replace('    void tint(int color){ink=color;word.setTextColor(color);icon.invalidate();}', '    void glow(float radius,int color){word.setShadowLayer(radius,0,0,color);}\n    void tint(int color){ink=color;word.setTextColor(color);if(color==Color.WHITE)glow(dp(5),0xffffffff);else glow(0,0);icon.invalidate();}')
s=s.replace('setVisibility(VISIBLE);bringToFront();box.setScaleX(.78f);', 'setVisibility(VISIBLE);bringToFront();requestFocus();glow(0,0);box.setScaleX(.78f);')
s=s.replace('tint(Color.WHITE);\n            postDelayed', 'tint(Color.WHITE);glow(dp(10),0xffffffff);\n            postDelayed')
s=s.replace('anim=ValueAnimator.ofFloat(0,1);anim.setDuration(125);anim.addUpdateListener(a->tint((int)colors.evaluate((float)a.getAnimatedValue(),Color.WHITE,INK)));anim.start();', 'anim=ValueAnimator.ofFloat(0,1);anim.setDuration(180);anim.addUpdateListener(a->{float f=(float)a.getAnimatedValue();tint((int)colors.evaluate(f,Color.WHITE,INK));glow(dp(10)*(1-f)+dp(3)*f,Color.argb((int)(255*(1-f)+120*f),158,242,198));});anim.start();')
s=s.replace('setVisibility(GONE);setAlpha(1);blur(0);', 'setVisibility(GONE);setAlpha(1);blur(0);glow(0,0);')
# Any tap on the LOCK surface is an explicit interruption; MainActivity also handles Back/Escape.
if 'setOnClickListener(v->cancel())' not in s:s=s.replace('setContentDescription("权限调取中，点击跳过动画");','setContentDescription("权限调取中，点击跳过动画");setOnClickListener(v->cancel());',1)
motion.write_text(s,encoding='utf-8')

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
s=s.replace('curtain=new View(this);curtain.setClickable(true);', 'curtain=new View(this);curtain.setClickable(true);curtain.setOnClickListener(v->stopMotion());')
p.write_text(s,encoding='utf-8')
