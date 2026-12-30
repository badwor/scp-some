from pathlib import Path

motion=Path('app/src/main/java/cn/badwor/scip/ArchiveMotion.java')
s=motion.read_text(encoding='utf-8')
s=s.replace('box.setScaleX(1.18f);box.setScaleY(1.18f);box.setAlpha(.24f);progress.setProgress(3);blur(dp(7));','box.setScaleX(.78f);box.setScaleY(.78f);box.setAlpha(.24f);progress.setProgress(3);blur(dp(7));')
s=s.replace('box.setScaleX(1.18f-.18f*f);box.setScaleY(1.18f-.18f*f);blur(dp(7)*(1-f));','box.setScaleX(.78f+.22f*f);box.setScaleY(.78f+.22f*f);blur(dp(7)*(1-f));')
motion.write_text(s,encoding='utf-8')

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
old='''    void readerBack(){stopMotion();if(catalog.getVisibility()==View.VISIBLE){closeReader();return;}if(!resetHistory&&reader.canGoBack()){session++;cancelArticle();show(reader);reader.goBack();}else if(fromCatalog){session++;ready=false;lastUrl=null;cancelArticle();show(catalog);reader.stopLoading();message("");}else closeReader();}'''
new='''    void readerBack(){
        stopMotion();
        if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();show(reader);message("");return;}
        if(catalog.getVisibility()==View.VISIBLE){closeReader();return;}
        if(!resetHistory&&reader.canGoBack()){session++;cancelArticle();show(reader);reader.goBack();}
        else if(fromCatalog){session++;ready=false;lastUrl=null;cancelArticle();show(catalog);reader.stopLoading();message("");}
        else closeReader();
    }'''
if old in s:s=s.replace(old,new,1)
else:
    old2='''    void readerBack(){stopMotion();'''
    if old2 in s:s=s.replace(old2,'    void readerBack(){\n        if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();show(reader);message("");return;}\n        stopMotion();',1)
# onBackPressed reaches readerBack; this explicit branch prevents returning to the original web page from terminal article.
old3='''        if(terminal.getVisibility()!=View.VISIBLE){readerBack();return;}'''
new3='''        if(terminal.getVisibility()!=View.VISIBLE){
            if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();show(reader);message("");return;}
            readerBack();return;
        }'''
s=s.replace(old3,new3,1)
p.write_text(s,encoding='utf-8')
