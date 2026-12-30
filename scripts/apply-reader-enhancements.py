from pathlib import Path
import re

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
def rep(old,new):
    global s
    if new in s:return
    if old not in s:raise AssertionError(old)
    s=s.replace(old,new,1)
rep('String lastUrl,extractor,template,typing,articleUrl,anomalyScript;', 'String lastUrl,extractor,template,typing,articleUrl,anomalyScript,backupJson;\n    ReaderLibrary library;')
rep('super.onCreate(state);\n        terminalMode=', 'super.onCreate(state);\n        library=new ReaderLibrary(this);\n        terminalMode=')
methods='''    String libraryUrl(){return lastUrl;}
    void toggleLibrary(String kind){
        if(libraryUrl()==null)return;
        try{boolean added=library.toggle(libraryUrl(),libraryUrl(),kind,String.valueOf(System.currentTimeMillis()));notice((added?"已加入":"已移除")+("favorite".equals(kind)?"收藏":"书签"));}
        catch(Exception e){notice("本地资料库已满");}
    }
    void readerSettings(){
        final String[] choices={"字体 17 / 标准宽度","字体 19 / 标准宽度","字体 21 / 标准宽度","字体 17 / 加宽阅读"};
        int checked=library.fontSize()==21?2:(library.fontSize()==19?1:(library.lineWidth()>760?3:0));
        new android.app.AlertDialog.Builder(this).setTitle("阅读设置 / LOCAL").setSingleChoiceItems(choices,checked,(d,which)->{
            library.setReading(which==1?19:which==2?21:17,which==3?820:720);applyReaderSettings();d.dismiss();
        }).setNegativeButton("取消",null).show();
    }
    void applyReaderSettings(){
        String js="(()=>{document.documentElement.style.setProperty('--scip-reader-size','"+library.fontSize()+"px');document.documentElement.style.setProperty('--scip-reader-width','"+library.lineWidth()+"px');document.querySelector('main')?.style.setProperty('max-width','var(--scip-reader-width)');document.body.style.fontSize='var(--scip-reader-size)'})()";
        for(WebView w:new WebView[]{reader,article})w.evaluateJavascript(js,null);
    }
    void backup(){
        backupJson=library.exportData().toString();
        try{startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/json").putExtra(Intent.EXTRA_TITLE,"SCiP-reader-backup.json"),13);}catch(Exception e){backupJson=null;notice("无法创建备份文件");}
    }
    void restore(){try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/json"),14);}catch(Exception e){notice("无法打开备份文件");}}

'''
rep('    void menu(){',methods+'    void menu(){')
needle='        menu.add("00  返回终端",true,this::closeReader);\n'
add='''        menu.add("00  返回终端",true,this::closeReader);
        menu.add("05  收藏当前档案",lastUrl!=null,()->toggleLibrary("favorite"));
        menu.add("06  添加书签",lastUrl!=null,()->toggleLibrary("bookmark"));
        menu.add("07  阅读设置",true,this::readerSettings);
        menu.add("08  导出阅读器备份",true,this::backup);
        menu.add("09  导入阅读器备份",true,this::restore);
'''
rep(needle,add)
old='''        if(code==SAVE){byte[] bytes=png;png=null;if(bytes==null||u==null)return;final Uri dest=u;
            new Thread(()->{try(OutputStream out=getContentResolver().openOutputStream(dest,"wt")){if(out==null)throw new IOException();out.write(bytes);}catch(Exception e){runOnUiThread(()->notice("保存失败"));return;}runOnUiThread(()->notice("工作证已保存"));}).start();}
'''
new=old+'''        if(code==13&&backupJson!=null&&u!=null){String json=backupJson;backupJson=null;final Uri dest=u;
            new Thread(()->{try(OutputStream out=getContentResolver().openOutputStream(dest,"wt")){if(out==null)throw new IOException();out.write(json.getBytes(StandardCharsets.UTF_8));}catch(Exception e){runOnUiThread(()->notice("备份保存失败"));return;}runOnUiThread(()->notice("阅读器备份已导出"));}).start();}
        if(code==14&&u!=null){final Uri src=u;new Thread(()->{try(InputStream in=getContentResolver().openInputStream(src)){if(in==null)throw new IOException();StringBuilder b=new StringBuilder();byte[] buf=new byte[4096];for(int n;(n=in.read(buf))>0&&b.length()<2000000;)b.append(new String(buf,0,n,StandardCharsets.UTF_8));boolean ok=library.importData(new JSONObject(b.toString()));runOnUiThread(()->notice(ok?"阅读器备份已导入":"备份格式无效"));}catch(Exception e){runOnUiThread(()->notice("备份读取失败"));}}).start();}
'''
rep(old,new)
p.write_text(s,encoding='utf-8')

# Add the same reader preference variables to the isolated HTML's CSS.
p=Path('app/src/main/assets/reader-page.html');h=p.read_text(encoding='utf-8')
if '--scip-reader-size' not in h:h=h.replace('</style><style id="scip-theme-style">','body{font-size:var(--scip-reader-size,17px)}main{max-width:var(--scip-reader-width,720px)}</style><style id="scip-theme-style">',1)
p.write_text(h,encoding='utf-8')
