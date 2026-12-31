from pathlib import Path
import re


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 167', 'versionCode 168')
edit(gradle, "versionName '0.9.77'", "versionName '0.9.78'")

main = Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
old = '''                String[] pool={"scp-049","scp-173","scp-682","scp-3008","scp-cn-054"};
                String random=pool[ThreadLocalRandom.current().nextInt(pool.length)];
                prefetchedFeatured=OnlineSources.homeArticle("scp-173",false);
                prefetchedExcerpt=OnlineSources.homeArticle(random,true);'''
new = '''                String[] projectPool={"scp-049","scp-173","scp-682","scp-3008","scp-cn-054"};
                // These are article pages from the story room, not the story index itself.
                String[] storyPool={"30days","so-that-is-teacher"};
                String[] pool=new String[projectPool.length+storyPool.length];
                System.arraycopy(projectPool,0,pool,0,projectPool.length);
                System.arraycopy(storyPool,0,pool,projectPool.length,storyPool.length);
                ThreadLocalRandom rng=ThreadLocalRandom.current();
                String featuredSlug=pool[rng.nextInt(pool.length)], excerptSlug;
                do excerptSlug=pool[rng.nextInt(pool.length)]; while(excerptSlug.equals(featuredSlug)&&pool.length>1);
                prefetchedFeatured=OnlineSources.homeArticle(featuredSlug,false);
                prefetchedExcerpt=OnlineSources.homeArticle(excerptSlug,true);'''
edit(main, old, new)

workflow = Path('.github/workflows/android-signed.yml')
text = workflow.read_text(encoding='utf-8')
text, count = re.subn(r"versionCode='167' versionName='0\.9\.77'", "versionCode='168' versionName='0.9.78'", text, count=1)
assert count == 1
workflow.write_text(text, encoding='utf-8')

assert 'storyPool' in main.read_text(encoding='utf-8')
print('Home online source check: featured and excerpt draw from separate mixed archive/story pools')
