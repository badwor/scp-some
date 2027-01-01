"""Exercise the conversion with the app's actual safelist and Jsoup 1.18.3."""
from pathlib import Path
import subprocess
import sys
import tempfile

jar = Path(sys.argv[1]).resolve()
args = [str(Path(x).resolve()) for x in sys.argv[2:]]
root = Path('app/src/main/java/cn/badwor/scip')
source = (root/'OnlineSources.java').read_text(encoding='utf-8')
start = source.index('org.jsoup.safety.Safelist tags=new')
end = source.index('String cleaned=',start)
policy = 'package cn.badwor.scip; final class ReaderEmbedPolicy { static org.jsoup.safety.Safelist safelist(){'+source[start:end]+'return tags;}}'
with tempfile.TemporaryDirectory() as tmp:
    file=Path(tmp)/'ReaderEmbedPolicy.java';file.write_text(policy,encoding='utf-8')
    subprocess.run(['javac','-encoding','UTF-8','-cp',str(jar),'-d',tmp,str(file),str(root/'ReaderComponents.java'),'scripts/fixtures/ReaderEmbedCheck.java'],check=True)
    subprocess.run(['java','-cp',tmp+':'+str(jar),'cn.badwor.scip.ReaderEmbedCheck',*args],check=True)
