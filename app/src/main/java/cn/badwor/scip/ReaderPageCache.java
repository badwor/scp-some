package cn.badwor.scip;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.Arrays;
import java.util.Comparator;

/** Disk cache for successful, sanitized article payloads. Never stores raw page scripts. */
final class ReaderPageCache {
    static final long WEEK=7L*24*60*60*1000;
    private static final int MAX_ENTRY=4*1024*1024, MAX_COUNT=160;
    private static final long MAX_TOTAL=48L*1024*1024;
    private final File directory;
    ReaderPageCache(File root){directory=new File(root,"reader-pages-v1");}
    static final class Entry {
        final String payload;
        final long savedAt;
        Entry(String payload,long savedAt){this.payload=payload;this.savedAt=savedAt;}
        boolean fresh(long now){return savedAt<=now&&now-savedAt<WEEK;}
    }
    private File file(String key){
        // The caller supplies a validated canonical article URL. Use its final path component.
        String slug=key.substring(key.lastIndexOf('/')+1);
        if(!slug.matches("[a-z0-9][a-z0-9_:-]{0,191}"))return null;
        // Escape ':' without creating collisions or exceeding a file-name length limit.
        return new File(directory,slug.replace(":","~")+".page");
    }
    synchronized Entry read(String key,long now){
        File f=file(key);
        if(f==null||!f.isFile())return null;
        long length=f.length();
        if(length<=8||length>MAX_ENTRY+8L){f.delete();return null;}
        try(DataInputStream in=new DataInputStream(new BufferedInputStream(new FileInputStream(f)))){
            long time=in.readLong();
            if(time<=0)throw new IOException("invalid timestamp");
            byte[] data=new byte[(int)length-8];in.readFully(data);
            f.setLastModified(now);
            return new Entry(new String(data,StandardCharsets.UTF_8),time);
        }catch(IOException e){f.delete();return null;}
    }
    synchronized boolean write(String key,String payload,long now){
        File f=file(key);
        if(f==null||now<=0||payload.isEmpty()||payload.length()>MAX_ENTRY)return false;
        byte[] data=payload.getBytes(StandardCharsets.UTF_8);
        if(data.length>MAX_ENTRY||!directory.isDirectory()&&!directory.mkdirs())return false;
        File temp=null;
        try{
            temp=File.createTempFile("page-",".tmp",directory);
            try(DataOutputStream out=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(temp)))){
                out.writeLong(now);out.write(data);
            }
            Files.move(temp.toPath(),f.toPath(),StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
            f.setLastModified(now);trim(f);return true;
        }catch(IOException e){return false;}
        finally{if(temp!=null)temp.delete();}
    }
    private void trim(File latest){
        File[] files=directory.listFiles((dir,name)->name.endsWith(".page"));
        if(files==null)return;
        Arrays.sort(files,Comparator.comparingLong(File::lastModified));
        long bytes=0;for(File f:files)bytes+=f.length();
        int count=files.length;
        for(File f:files){
            if(count<=MAX_COUNT&&bytes<=MAX_TOTAL)break;
            if(f.equals(latest))continue;
            long size=f.length();if(f.delete()){bytes-=size;count--;}
        }
    }
}
