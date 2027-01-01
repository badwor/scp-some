"""Check the image and attachment store without a live site or Android runtime."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

sources = Path('app/src/main/java/cn/badwor/scip')
with TemporaryDirectory() as folder:
    check = Path(folder)/'ResourceCheck.java'
    check.write_text('''package cn.badwor.scip;
import java.io.File;
import java.nio.file.Files;
import java.util.Arrays;
class ResourceCheck {
 static void expect(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]); ReaderResourceCache cache=new ReaderResourceCache(root);
  String pic="https://scp-wiki.wdfiles.com/local--files/scp-049/photo.png";
  String frame="https://scp-wiki-cn.wdfiles.com/local--html/fixture/";
  long t=1700000000000L;byte[] image={1,2,3};
  expect(cache.read(pic)==null);
  cache.write(pic,"image/png",image,t);cache.write(frame,"text/html",new byte[]{4},t);
  cache=new ReaderResourceCache(root);var hit=cache.read(pic);
  expect(hit.mime.equals("image/png")&&Arrays.equals(hit.bytes,image)&&hit.fresh(t+ReaderPageCache.WEEK-1));
  expect(!hit.fresh(t+ReaderPageCache.WEEK));
  cache.write(pic,"image/png",new byte[0],t+1);expect(Arrays.equals(cache.read(pic).bytes,image));
  cache.write(pic,"image/png",new byte[]{9},t+ReaderPageCache.WEEK);expect(cache.read(pic).bytes[0]==9);
  expect(cache.read(frame).mime.equals("text/html")&&cache.read(frame).bytes[0]==4);
  for(File file:new File(root,"reader-resources-v1").listFiles())Files.write(file.toPath(),new byte[]{0});
  expect(cache.read(pic)==null&&cache.read(frame)==null);
  System.out.println("PASS reader resources: disk persistence, seven-day TTL, valid replacement and corruption fallback");
 }
}
''', encoding='utf-8')
    subprocess.run(['javac','-d',folder,str(sources/'ReaderPageCache.java'),str(sources/'ReaderResourceCache.java'),str(check)],check=True)
    subprocess.run(['java','-cp',folder,'cn.badwor.scip.ResourceCheck',folder],check=True)
