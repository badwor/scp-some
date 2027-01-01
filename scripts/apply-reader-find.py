from pathlib import Path

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
def edit(old,new):
    global s
    assert s.count(old)==1,(old,s.count(old))
    s=s.replace(old,new,1)

edit('    @Override public void onCreate(Bundle state){','''    private ReaderFindBar findBar;
    private void showTerminalStatusBar(){
        WindowManager.LayoutParams attributes=getWindow().getAttributes();
        attributes.flags&=~WindowManager.LayoutParams.FLAG_FULLSCREEN;
        getWindow().setAttributes(attributes);
        int background=ThemeState.background();
        getWindow().setStatusBarColor(background);
        getWindow().getDecorView().setBackgroundColor(background);
        if(android.os.Build.VERSION.SDK_INT>=30){
            WindowInsetsController controller=getWindow().getInsetsController();
            if(controller!=null){
                controller.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_DEFAULT);
                controller.show(WindowInsets.Type.statusBars());
                controller.setSystemBarsAppearance(0,WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS);
            }
        }else{
            View decor=getWindow().getDecorView();
            decor.setSystemUiVisibility(decor.getSystemUiVisibility()&~View.SYSTEM_UI_FLAG_FULLSCREEN&~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
        }
    }
    @Override public void onWindowFocusChanged(boolean focused){
        super.onWindowFocusChanged(focused);
        if(focused)showTerminalStatusBar();
    }
    private void openReaderFind(){
        if(findBar!=null&&article.getVisibility()==View.VISIBLE&&!extracting&&!storyExiting){
            controls.setVisibility(View.GONE);findBar.open();
        }
    }
    private boolean closeReaderFind(){
        if(findBar==null||!findBar.isOpen())return false;
        findBar.dismiss();
        if(article.getVisibility()==View.VISIBLE&&!extracting&&!storyExiting)controls.setVisibility(View.VISIBLE);
        return true;
    }
    @Override public void onCreate(Bundle state){''')
edit('        setContentView(root);message','''        findBar=new ReaderFindBar(this,article,this::closeReaderFind);
        root.addView(findBar,new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
        findBar.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            FrameLayout.LayoutParams lp=(FrameLayout.LayoutParams)area.getLayoutParams();
            int height=findBar.isOpen()?findBar.getMeasuredHeight():0;
            if(lp.bottomMargin!=height){lp.bottomMargin=height;area.setLayoutParams(lp);}
        });
        setContentView(root);showTerminalStatusBar();message''')
edit('        findBar.dismiss();','''        findBar.dismiss();
        FrameLayout.LayoutParams lp=(FrameLayout.LayoutParams)area.getLayoutParams();
        if(lp.bottomMargin!=0){lp.bottomMargin=0;area.setLayoutParams(lp);}''')
edit('        menu.add("00  返回终端",true,this::closeReader);','''        menu.add("00  返回终端",true,this::closeReader);
        if(article.getVisibility()==View.VISIBLE&&!extracting)menu.add("02  页内查找",true,this::openReaderFind);''')
edit('    void cancelArticle(){','    void cancelArticle(){\n        closeReaderFind();')
edit('    @Override public void onBackPressed(){','    @Override public void onBackPressed(){\n        if(closeReaderFind())return;')
edit('ReaderMenu.applyTheme(bg,ink,edge,panel,alert);','ReaderMenu.applyTheme(bg,ink,edge,panel,alert);getWindow().setStatusBarColor(bg);getWindow().getDecorView().setBackgroundColor(bg);if(findBar!=null)findBar.paint();')
edit('||currentMenu!=null||!isLocalEffectsPage(view)', '||currentMenu!=null||(findBar!=null&&findBar.isOpen())||!isLocalEffectsPage(view)')
p.write_text(s,encoding='utf-8')
