package cn.badwor.scip;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Arrays;
import java.util.Comparator;

/** Bounded disk cache for successfully downloaded reader resources. */
final class ReaderResourceCache {
    private static final long MAX_TOTAL=112L*1024*1024;
    private static final int MAX_ENTRY=8*1024*1024;
    private final File dir;
    ReaderResourceCache(File root){dir=new File(root,"reader-resources-v1");}
    static final class Entry {
        final String mime;final byte[] bytes;final long time;
        Entry(String mime,byte[] bytes,long time){this.mime=mime;this.bytes=bytes;this.time=time;}
        boolean fresh(long now){return time>0&&time<=now&&now-time<ReaderPageCache.WEEK;}
    }
    private File file(String url){
        try{
            byte[] key=MessageDigest.getInstance("SHA-256").digest(url.getBytes(StandardCharsets.UTF_8));
            StringBuilder name=new StringBuilder(68);
            for(byte b:key){name.append(Character.forDigit((b&255)>>>4,16));name.append(Character.forDigit(b&15,16));}
            return new File(dir,name+".res");
        }catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
    synchronized Entry read(String key){
        File f=file(key);if(!f.isFile())return null;
        try(DataInputStream in=new DataInputStream(new BufferedInputStream(new FileInputStream(f)))){
            long time=in.readLong();String mime=in.readUTF();int n=in.readInt();
            if(time<=0||n<=0||n>MAX_ENTRY||mime.length()>64||!mime.matches("(?:image/[a-z+.-]+|text/html)"))throw new IOException("invalid cached resource");
            byte[] bytes=new byte[n];in.readFully(bytes);if(in.read()!=-1)throw new IOException("extra resource bytes");
            f.setLastModified(System.currentTimeMillis());return new Entry(mime,bytes,time);
        }catch(IOException e){f.delete();return null;}
    }
    synchronized void write(String key,String mime,byte[] bytes,long now){
        if(bytes.length==0||bytes.length>MAX_ENTRY||now<=0||!mime.matches("(?:image/[a-z+.-]+|text/html)")||!dir.isDirectory()&&!dir.mkdirs())return;
        File f=file(key), temp=null;
        try{
            temp=File.createTempFile("resource-",".tmp",dir);
            try(DataOutputStream out=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(temp)))){
                out.writeLong(now);out.writeUTF(mime);out.writeInt(bytes.length);out.write(bytes);
            }
            Files.move(temp.toPath(),f.toPath(),StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
            File[] files=dir.listFiles((d,n)->n.endsWith(".res"));if(files==null)return;
            long total=0;for(File item:files)total+=item.length();
            if(total>MAX_TOTAL||files.length>900){
                Arrays.sort(files,Comparator.comparingLong(File::lastModified));int count=files.length;
                for(File item:files){if(total<=MAX_TOTAL&&count<=900)break;long size=item.length();if(!item.equals(f)&&item.delete()){total-=size;count--;}}
            }
        }catch(IOException ignored){}finally{if(temp!=null)temp.delete();}
    }
}
