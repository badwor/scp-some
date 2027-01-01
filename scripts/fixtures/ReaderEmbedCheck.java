package cn.badwor.scip;

import java.nio.file.Files;
import java.nio.file.Path;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Element;

final class ReaderEmbedCheck {
    private static void require(boolean ok,String label){if(!ok)throw new AssertionError(label);}
    public static void main(String[] args) throws Exception {
        String page="https://scp-wiki-cn.wikidot.com/scp-containment-breach-secondly";
        String path="/scp-containment-breach-secondly/html/0f3a457ea2c0f370e10d0858d3f114d53d4a1c90-15956766542057683409";
        String finalUrl=ReaderComponents.publicFrameUrl("https://scp-wiki-cn.wikidot.com"+path);
        require(finalUrl!=null&&finalUrl.startsWith("https://scp-wiki-cn.wdfiles.com/local--html/"),"attachment mapping");
        require(finalUrl.equals(ReaderComponents.publicFrameUrl(finalUrl)),"canonical URL");
        require(ReaderComponents.isAttachmentFrame(finalUrl)&&!ReaderComponents.isAttachmentFrame("https://scp-wiki-cn.wikidot.com"+path),"frame navigation stays on attachment origin");
        for(String url:new String[]{"http://scp-wiki-cn.wikidot.com"+path,"https://other.example"+path,finalUrl+"?login=1",finalUrl.replace("https://","https://other@"),page,"javascript:alert(1)"})
            require(ReaderComponents.publicFrameUrl(url)==null,"rejected URL");
        String fixture="<p><iframe class=html-block-iframe src='"+path+"' allow='camera' sandbox='allow-same-origin allow-forms' onload='bad()'></iframe></p>"
            +"<iframe class=html-block-iframe style='display:none' src='"+path+"'></iframe><iframe src='https://other.example/other'></iframe>"
            +"<form action='/login'><input></form><audio autoplay src='https://scp-wiki-cn.wdfiles.com/local--files/example/a.mp3'></audio>";
        Element body=Jsoup.parseBodyFragment(fixture,page).body();
        ReaderComponents.convert(body);
        String clean=Jsoup.clean(body.html(),page,ReaderEmbedPolicy.safelist());
        Element output=Jsoup.parseBodyFragment(clean,page).body();
        require(output.select("iframe").size()==1,"only one public frame");
        Element frame=output.selectFirst("iframe");
        require(finalUrl.equals(frame.attr("src")),"canonical source survives cleaner");
        require(frame.attr("sandbox").equals("allow-scripts")&&!frame.hasAttr("allow")&&!frame.hasAttr("onload"),"sandbox permissions");
        require(output.select("form,input").isEmpty(),"no login form");
        require(output.selectFirst("audio").hasAttr("controls")&&!output.selectFirst("audio").hasAttr("autoplay"),"media controls");
        if(args.length>0){
            Element article=Jsoup.parse(Files.readString(Path.of(args[0])),page).selectFirst("#page-content");
            require(article!=null,"actual article body");
            ReaderComponents.convert(article);
            Element converted=Jsoup.parseBodyFragment(Jsoup.clean(article.html(),page,ReaderEmbedPolicy.safelist()),page).body();
            require(converted.select("iframe").size()==1&&finalUrl.equals(converted.selectFirst("iframe").attr("src")),"actual article embed survives cleaner");
            System.out.println("PASS actual article HTML: public embed survives reformatting");
        }
        System.out.println("PASS Jsoup 1.18.3: anonymous attachment, sandbox, media and fallback");
    }
}
