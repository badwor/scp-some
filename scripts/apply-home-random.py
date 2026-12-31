from pathlib import Path

def edit(path, old, new):
    text=path.read_text(encoding='utf-8')
    assert text.count(old)==1,(path,old)
    path.write_text(text.replace(old,new,1),encoding='utf-8')

gradle=Path('app/build.gradle')
edit(gradle,'versionCode 167','versionCode 168')
edit(gradle,"versionName '0.9.77'","versionName '0.9.78'")

main=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
edit(main,'''                String[] pool={"scp-049","scp-173","scp-682","scp-3008","scp-cn-054"};
                String random=pool[ThreadLocalRandom.current().nextInt(pool.length)];
                prefetchedFeatured=OnlineSources.homeArticle("scp-173",false);
                prefetchedExcerpt=OnlineSources.homeArticle(random,true);''','''                JSONObject[] pair=HomeArticleIndex.draw(getApplicationContext(),prefetchedFeatured,prefetchedExcerpt);
                if(pair[0].optBoolean("online")||prefetchedFeatured==null)prefetchedFeatured=pair[0];
                if(pair[1].optBoolean("online")||prefetchedExcerpt==null)prefetchedExcerpt=pair[1];''')
edit(main,'    void prefetchHomeOnline(){','    synchronized void prefetchHomeOnline(){')
edit(main,'''                runOnUiThread(this::applyPrefetchedHomeOnline);
            }finally{homeFetchRunning=false;}''','''            }finally{homeFetchRunning=false;runOnUiThread(this::applyPrefetchedHomeOnline);}''')
print('Home previews sample the bundled public site-wide URL index')
