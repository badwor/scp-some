from pathlib import Path
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    (p/'android/os').mkdir(parents=True)
    (p/'android/util').mkdir()
    (p/'android/os/SystemClock.java').write_text('package android.os; public class SystemClock { public static long elapsedRealtime(){return 0;} }')
    (p/'android/util/Log.java').write_text('package android.util; public class Log { public static int w(String a,String b,Throwable c){throw new AssertionError(c);} }')
    runner=p/'OperationLogCheck.java'
    runner.write_text(r'''package cn.badwor.scip;
import java.io.*;
import java.nio.file.*;
import java.util.concurrent.*;
public class OperationLogCheck {
  public static void main(String[] args) throws Exception {
    File dir=new File(args[0]);
    OperationLog.start(dir,"process="+args[1]);
    OperationLog.start(dir,"duplicate");
    if(args[1].equals("first")){
      OperationLog.info("early.event","line\ninjection");
      for(int i=0;i<200;i++)OperationLog.info("large.event","x".repeat(300));
    }
    String target=OperationLog.target("https://scp-wiki-cn.wikidot.com/scp-173?token=secret#private");
    if(!target.equals("scp-wiki-cn.wikidot.com/scp-173"))throw new AssertionError(target);
    if(!OperationLog.failure(new IOException("HTTP 503")).contains("503"))throw new AssertionError();
    if(OperationLog.failure(new IOException("secret value")).contains("secret"))throw new AssertionError();
    OperationLog.warn("wiki.request_failed","target="+target);
    CompletableFuture<Void> done=new CompletableFuture<>();
    OperationLog.run(()->{
      try{
        String preview=OperationLog.preview();
        if(!preview.startsWith("[Earlier entries")||!preview.contains("wiki.request_failed")||preview.length()>50000)throw new AssertionError(preview.length());
        try(OutputStream out=Files.newOutputStream(dir.toPath().resolve("export.log"))){OperationLog.copy(out);}
        done.complete(null);
      }catch(Throwable e){done.completeExceptionally(e);}
    });
    try{done.get(10,TimeUnit.SECONDS);}catch(Exception e){e.printStackTrace();System.exit(1);}
    System.exit(0);
  }
}
''')
    source='app/src/main/java/cn/badwor/scip/OperationLog.java'
    subprocess.run(['javac','-d',d,source,str(runner),str(p/'android/os/SystemClock.java'),str(p/'android/util/Log.java')],check=True)
    for launch in ('first','second'):
        subprocess.run(['java','-cp',d,'cn.badwor.scip.OperationLogCheck',d,launch],check=True,timeout=15)
    original=(p/'operation-history.log').read_bytes()
    assert original==(p/'export.log').read_bytes()
    text=original.decode('ascii')
    assert text.count('=== COLD START')==2 and 'duplicate' not in text
    assert text.index('process=first')<text.index('early.event')<text.index('process=second')
    assert 'line?injection' in text and 'secret' not in text and 'private' not in text
    print('PASS operation log: persisted across processes, ordered and sanitized, bounded preview, exact export')
