from pathlib import Path
import re

online=Path('app/src/main/java/cn/badwor/scip/OnlineSources.java')
s=online.read_text(encoding='utf-8')
if 'java.util.concurrent.ThreadLocalRandom' not in s:s=s.replace('import org.json.*;','import org.json.*;\nimport java.util.concurrent.ThreadLocalRandom;')
s=s.replace('}catch(Exception e){return out.put("online",false);}\n    }\n}', '}catch(Exception e){try{out.put("online",false);}catch(Exception ignored){}return out;}\n    }\n}')
online.write_text(s,encoding='utf-8')

main=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=main.read_text(encoding='utf-8')
first=s.find('    final class HomeOnlineBridge {');second=s.find('    /* bridge already patched */\n    final class HomeOnlineBridge {')
if first>=0 and second>first:s=s[:first]+s[second+len('    /* bridge already patched */\n'):]
s=s.replace('OnlineSources.homeArticle("scp-173");','OnlineSources.homeArticle("scp-173",false);').replace('OnlineSources.homeArticle(random);','OnlineSources.homeArticle(random,true);')
if 'volatile JSONObject prefetchedFeatured' not in s:s=s.replace('ReaderLibrary library;','ReaderLibrary library;\n    volatile JSONObject prefetchedFeatured,prefetchedExcerpt;\n    volatile boolean homeFetchRunning,homePageReady;')
if 'void prefetchHomeOnline(){' not in s:
    marker='    void syncTheme(){}'
    # A previous patch normally supplies this block; leave source unchanged if absent.
# Let the existing bridge remain the single source of launch behavior.
s=s.replace('area.postDelayed(()->openReader(url,false),520)', 'area.postDelayed(()->openReader(url,false),180)')
main.write_text(s,encoding='utf-8')

h=Path('index.html');s=h.read_text(encoding='utf-8')
# Existing home transition JS is retained; only the native delay is shortened above.
h.write_text(s,encoding='utf-8')
