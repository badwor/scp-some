from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
s=s.replace('import org.json.JSONTokener;','import org.json.JSONTokener;\nimport org.json.JSONObject;')
marker='    @Override public void onCreate(Bundle state){'
methods='''    void syncTheme(){
        if(terminal==null)return;
        terminal.evaluateJavascript("(()=>{try{const p=JSON.parse(localStorage.getItem('cn07-settings')||'{}');return JSON.stringify({theme:p.theme||'green',alert:document.body.classList.contains('alert')})}catch(e){return '{}'}})()",v->{
            try{Object raw=new JSONTokener(v).nextValue();JSONObject o=new JSONObject(raw instanceof String?(String)raw:"{}");applyTheme(o.optString("theme","green"),o.optBoolean("alert",false));}catch(Exception ignored){}
        });
    }
    void applyTheme(String theme,boolean alert){
        ThemeState.set(theme,alert); int bg=ThemeState.background(),ink=ThemeState.ink(),edge=ThemeState.edge(),panel=ThemeState.panel();
        area.setBackgroundColor(bg); for(WebView w:new WebView[]{terminal,reader,article,catalog})w.setBackgroundColor(bg);
        if(lock!=null)lock.applyTheme(bg,ink,edge,alert); ReaderMenu.applyTheme(bg,ink,edge,panel,alert);
        String js="(()=>{const r=document.documentElement,b=document.body;if(!b)return;const a="+alert+",t='"+theme.replace("'","")+"';r.style.setProperty('--scip-bg',a?'#000':t==='blue'?'#09131f':t==='gold'?'#18140e':t==='gray'?'#101115':'#081310');r.style.setProperty('--scip-ink',a?'#ff998a':t==='blue'?'#96d5ff':t==='gold'?'#ffd28b':t==='gray'?'#e9e9ed':'#9ef2c6');r.style.setProperty('--scip-edge',a?'#66332f':t==='blue'?'#304f69':t==='gold'?'#655334':t==='gray'?'#474952':'#34574a');b.classList.add('scip-themed');b.classList.toggle('scip-alert',a)})()";
        for(WebView w:new WebView[]{article,catalog})if(w.getVisibility()==View.VISIBLE)w.evaluateJavascript(js,null);
        if(reader.getVisibility()==View.VISIBLE)reader.evaluateJavascript("(()=>{let s=document.getElementById('scip-theme');if(!s){s=document.createElement('style');s.id='scip-theme';document.head.appendChild(s)}s.textContent='body{background:"+(alert?"#000":ThemeState.css(theme,"bg"))+" !important;color:"+(alert?"#e1d7d5":ThemeState.css(theme,"ink"))+" !important}body:after{content:\"\";display:"+(alert?"block":"none")+";position:fixed;inset:0;pointer-events:none;z-index:2147483647;background:radial-gradient(ellipse at center,transparent 28%,#0005 100%)}';})()",null);
    }

'''
if 'void syncTheme()' not in s:s=s.replace(marker,methods+marker)
s=s.replace('    void menu(){\n        if(currentMenu!=null)', '    void menu(){\n        syncTheme();\n        if(currentMenu!=null)')
s=s.replace('    void openReader(String url,boolean catalogSource){lastUrl=url;', '    void openReader(String url,boolean catalogSource){syncTheme();lastUrl=url;')
s=s.replace('ready=true;bar.setVisibility(View.GONE);if(terminalMode&&!extracting)', 'ready=true;bar.setVisibility(View.GONE);syncTheme();if(terminalMode&&!extracting)')
s=s.replace('    @Override protected void onActivityResult', '    @Override protected void onResume(){super.onResume();syncTheme();}\n\n    @Override protected void onActivityResult')
main.write_text(s)
(root/'app/src/main/java/cn/badwor/scip/ThemeState.java').write_text('''package cn.badwor.scip;\n\nfinal class ThemeState {\n    static String theme="green"; static boolean alert;\n    static void set(String t, boolean a){theme=("blue".equals(t)||"gold".equals(t)||"gray".equals(t))?t:"green";alert=a;}\n    static int background(){return alert?0xff000000:"blue".equals(theme)?0xff09131f:"gold".equals(theme)?0xff18140e:"gray".equals(theme)?0xff101115:0xff081310;}\n    static int ink(){return alert?0xffff998a:"blue".equals(theme)?0xff96d5ff:"gold".equals(theme)?0xffffd28b:"gray".equals(theme)?0xffe9e9ed:0xff9ef2c6;}\n    static int edge(){return alert?0xff66332f:"blue".equals(theme)?0xff304f69:"gold".equals(theme)?0xff655334:"gray".equals(theme)?0xff474952:0xff34574a;}\n    static int panel(){return alert?0xff100c0c:"blue".equals(theme)?0xff102338:"gold".equals(theme)?0xff292217:"gray".equals(theme)?0xff202127:0xff10231d;}\n    static String css(String t,String what){if("bg".equals(what))return "blue".equals(t)?"#09131f":"gold".equals(t)?"#18140e":"gray".equals(t)?"#101115":"#081310";return "blue".equals(t)?"#96d5ff":"gold".equals(t)?"#ffd28b":"gray".equals(t)?"#e9e9ed":"#9ef2c6";}\n}\n'''.replace('\\n','\n'))
am=root/'app/src/main/java/cn/badwor/scip/ArchiveMotion.java'; a=am.read_text(); a=a.replace('    void tint(int color){ink=color;word.setTextColor(color);icon.invalidate();}', '    void tint(int color){ink=color;word.setTextColor(color);icon.invalidate();}\n    void applyTheme(int bg,int color,int edge,boolean alert){setBackgroundColor(bg);ink=color;word.setTextColor(color);progress.setProgressTintList(ColorStateList.valueOf(color));icon.invalidate();}'); am.write_text(a)
rm=root/'app/src/main/java/cn/badwor/scip/ReaderMenu.java'; r=rm.read_text(); r=r.replace('    static final int INK=0xff9ef2c6, EDGE=0xff34574a, BG=0xff10231d;', '    static int INK=0xff9ef2c6, EDGE=0xff34574a, BG=0xff10231d;\n    static void applyTheme(int bg,int ink,int edge,int panel,boolean alert){INK=ink;EDGE=edge;BG=panel;}'); rm.write_text(r)
css='<style id="scip-theme-style">body.scip-themed{background:var(--scip-bg)!important;color:var(--scip-ink)!important}body.scip-themed a,body.scip-themed h1,body.scip-themed h2,body.scip-themed h3,body.scip-themed .index,body.scip-themed .code,body.scip-themed .arrow{color:var(--scip-ink)!important}body.scip-themed button,body.scip-themed input,body.scip-themed select{background:color-mix(in srgb,var(--scip-bg),white 8%)!important;border-color:var(--scip-edge)!important;color:var(--scip-ink)!important}body.scip-alert:after{content:"";position:fixed;inset:0;pointer-events:none;z-index:999;background:radial-gradient(ellipse at center,transparent 28%,#0008 100%)}body.scip-alert{background:#000!important;color:#e1d7d5!important}</style>'
for f in ['app/src/main/assets/reader-page.html','app/src/main/assets/catalog.html']:
 p=root/f; p.write_text(p.read_text().replace('</head>',css+'</head>'))
g=root/'app/build.gradle'; g.write_text(g.read_text().replace('versionCode 113','versionCode 114').replace("versionName '0.9.23'","versionName '0.9.24'"))
