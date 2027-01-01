"""Verify disk persistence, expiry, replacement and eviction on the JVM."""
from pathlib import Path
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    test=root/'CacheCheck.java'
    test.write_text('''package cn.badwor.scip;
import java.io.File;
import java.nio.file.*;
class CacheCheck {
 static void require(boolean value){if(!value)throw new AssertionError();}
 static String key(String name){return "https://scp-wiki-cn.wikidot.com/"+name;}
 public static void main(String[] args)throws Exception {
  File root=new File(args[0]);long now=1700000000000L;
  ReaderPageCache cache=new ReaderPageCache(root);
  require(cache.read(key("scp-173"),now)==null);
  require(cache.write(key("scp-173"),"first 正文",now));
  cache=new ReaderPageCache(root);
  var hit=cache.read(key("scp-173"),now+ReaderPageCache.WEEK-1);
  require(hit.payload.equals("first 正文")&&hit.fresh(now+ReaderPageCache.WEEK-1));
  require(!hit.fresh(now+ReaderPageCache.WEEK)&&!hit.fresh(now-1));
  require(cache.read(key("scp-173"),now+2*ReaderPageCache.WEEK).payload.equals("first 正文"));
  require(!cache.write(key("scp-173"),"x".repeat(5*1024*1024),now+1));
  require(cache.read(key("scp-173"),now).payload.equals("first 正文"));
  require(cache.write(key("scp-173"),"second",now+ReaderPageCache.WEEK));
  require(cache.read(key("scp-173"),now+ReaderPageCache.WEEK).payload.equals("second"));
  require(cache.write(key("tales:example"),"valid",now));
  require(!cache.write(key("tales~example"),"invalid",now));
  Files.write(root.toPath().resolve("reader-pages-v1/tales~example.page"),new byte[]{1});
  require(cache.read(key("tales:example"),now)==null);
  for(int i=0;i<162;i++)require(cache.write(key("entry-"+i),"data",now+i));
  require(cache.read(key("entry-0"),now+500)==null&&cache.read(key("entry-161"),now+500)!=null);
  System.out.println("PASS reader page cache: persistence, 7-day expiry, stale reads, replacement, bounds and eviction");
 }
}
''',encoding='utf-8')
    source='app/src/main/java/cn/badwor/scip/ReaderPageCache.java'
    subprocess.run(['javac','-encoding','UTF-8','-d',tmp,source,str(test)],check=True)
    subprocess.run(['java','-cp',tmp,'cn.badwor.scip.CacheCheck',tmp],check=True)
