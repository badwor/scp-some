package cn.badwor.scip;

import android.webkit.WebResourceResponse;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.Semaphore;
import javax.net.ssl.HttpsURLConnection;

/** Fetch only the validated public HTML frame, without copying WebView request headers. */
final class ReaderAttachment {
    private static final int MAX_BYTES=1024*1024;
    private static final Semaphore SLOTS=new Semaphore(2);
    private static final String POLICY="sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline' https://scp-wiki-cn.wdfiles.com https://scp-wiki-cn.wikidot.com; style-src 'unsafe-inline' https:; img-src https: data:; media-src https:; font-src https: data:; form-action 'none'; base-uri 'none'";
    private ReaderAttachment(){}

    static WebResourceResponse load(String url,ReaderResourceCache cache){
        if(!ReaderComponents.isAttachmentFrame(url))return unavailable();
        String key=url.split("#",2)[0];
        ReaderResourceCache.Entry old=cache.read(key);
        if(old!=null&&old.fresh(System.currentTimeMillis()))return response(200,"OK",old.bytes,POLICY);
        if(!SLOTS.tryAcquire()){
            OperationLog.warn("reader.attachment_busy","target="+OperationLog.target(url));
            return old==null?unavailable():response(200,"OK",old.bytes,POLICY);
        }
        long start=OperationLog.now();String target="target="+OperationLog.target(url);
        HttpsURLConnection conn=null;
        OperationLog.info("reader.attachment_fetch",target);
        try{
            conn=(HttpsURLConnection)URI.create(url).toURL().openConnection();
            conn.setInstanceFollowRedirects(false);conn.setUseCaches(false);
            conn.setConnectTimeout(4500);conn.setReadTimeout(4500);
            conn.setRequestProperty("Accept","text/html");
            conn.setRequestProperty("User-Agent","SCIP-NET Android Reader");
            int status=conn.getResponseCode();
            if(status!=200)throw new IOException("HTTP "+status);
            String type=conn.getContentType();
            if(type==null||!type.split(";",2)[0].trim().equalsIgnoreCase("text/html"))throw new IOException("unexpected content type");
            if(conn.getContentLength()>MAX_BYTES)throw new IOException("attachment size limit");
            byte[] bytes;
            try(InputStream in=conn.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] buf=new byte[8192];
                for(int n;(n=in.read(buf))!=-1;){
                    if(out.size()+n>MAX_BYTES||OperationLog.now()-start>10000)throw new IOException("attachment size or time limit");
                    out.write(buf,0,n);
                }
                bytes=out.toByteArray();
            }
            if(bytes.length==0)throw new IOException("empty attachment");
            OperationLog.info("reader.attachment_loaded",target+" http_status=200 bytes="+bytes.length+OperationLog.elapsed(start));
            cache.write(key,"text/html",bytes,System.currentTimeMillis());
            return response(200,"OK",bytes,POLICY);
        }catch(IOException | RuntimeException e){
            OperationLog.warn("reader.attachment_failed",target+" error="+OperationLog.failure(e)+OperationLog.elapsed(start));
            return old==null?unavailable():response(200,"OK",old.bytes,POLICY);
        }finally{
            if(conn!=null)conn.disconnect();
            SLOTS.release();
        }
    }

    private static WebResourceResponse unavailable(){
        String html="<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            +"<style>body{margin:0;padding:18px;background:#101716;color:#dce9e4;font:15px/1.65 sans-serif}strong{color:#9ef2c6}</style>"
            +"<strong>互动内容暂时无法加载</strong><p>未能连接官网附件，正文仍可阅读。可用互动框上方的按钮重试。</p>";
        return response(502,"Attachment unavailable",html.getBytes(StandardCharsets.UTF_8),"sandbox; default-src 'none'; style-src 'unsafe-inline'");
    }

    private static WebResourceResponse response(int code,String reason,byte[] data,String policy){
        return new WebResourceResponse("text/html","UTF-8",code,reason,Map.of("Cache-Control","no-store","Content-Security-Policy",policy,"X-Content-Type-Options","nosniff"),new ByteArrayInputStream(data));
    }
}
