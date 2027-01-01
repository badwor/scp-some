package cn.badwor.scip;

import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** App-private, append-only journal. All file operations use one worker. */
final class OperationLog {
    private static final ExecutorService WORKER=Executors.newSingleThreadExecutor();
    private static File file;
    private static final int PREVIEW=48*1024;
    private static final String EARLIER="[Earlier entries are included in the exported log.]\n\n";
    private OperationLog(){}
    static synchronized void start(File folder,String details){
        if(file!=null)return;
        file=new File(folder,"operation-history.log");
        enqueue("\n=== COLD START | "+Instant.now()+" ===\n");
        info("app.start",details);
    }
    static void info(String event,String fields){write("INFO",event,fields);}
    static void warn(String event,String fields){write("WARN",event,fields);}
    static synchronized void write(String level,String event,String fields){
        if(file==null)return;
        enqueue(Instant.now()+" ["+ascii(level,8)+"] "+ascii(event,80)+(fields==null||fields.isEmpty()?"":" | "+ascii(fields,1000))+"\n");
    }
    private static String ascii(String s,int limit){return s.substring(0,Math.min(s.length(),limit)).replaceAll("[^ -~]","?");}
    private static void enqueue(String text){
        final File target=file;
        WORKER.execute(()->{try(FileOutputStream out=new FileOutputStream(target,true)){
            out.write(text.getBytes(StandardCharsets.UTF_8));
        }catch(IOException | SecurityException e){android.util.Log.w("SCIP-NET","Operation journal write failed",e);}});
    }
    static void run(Runnable job){WORKER.execute(job);}
    // Called on the worker, after all previously submitted entries have been written.
    static String preview() throws IOException {
        if(file==null||!file.exists())return "No entries recorded yet.";
        try(RandomAccessFile in=new RandomAccessFile(file,"r")){
            boolean clipped=in.length()>PREVIEW;
            if(clipped){in.seek(in.length()-PREVIEW);in.readLine();}
            byte[] data=new byte[(int)(in.length()-in.getFilePointer())];in.readFully(data);
            return (clipped?EARLIER:"")+new String(data,StandardCharsets.UTF_8);
        }
    }
    static void copy(OutputStream out) throws IOException {
        if(file==null)throw new IOException("journal unavailable");
        try(InputStream in=new FileInputStream(file)){
            byte[] buf=new byte[8192];for(int n;(n=in.read(buf))!=-1;)out.write(buf,0,n);
        }
    }
    static String target(String url){
        try{
            URI u=URI.create(url);String h=u.getHost(),p=u.getRawPath();
            if(h!=null&&h.matches("[A-Za-z0-9.-]{1,100}")&&p!=null&&p.matches("/[A-Za-z0-9_:/.-]{0,192}"))return h+p;
            return h!=null&&h.matches("[A-Za-z0-9.-]{1,100}")?h+"/[redacted]":"[redacted]";
        }catch(IllegalArgumentException | NullPointerException ignored){return "[redacted]";}
    }
    static String failure(Exception e){
        String m=e.getMessage(),kind=e.getClass().getSimpleName();
        if(m!=null&&(m.matches("HTTP [0-9]{3}")||m.matches("(?:missing|empty|invalid|unsafe|unexpected|redirect without|unrecognized|release response) [a-z ]{2,48}")))return kind+"; reason="+m;
        return kind;
    }
    static long now(){return android.os.SystemClock.elapsedRealtime();}
    static String elapsed(long start){return " elapsed_ms="+(now()-start);}
}
