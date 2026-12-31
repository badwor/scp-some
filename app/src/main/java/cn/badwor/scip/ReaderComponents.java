package cn.badwor.scip;

import java.net.URI;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.jsoup.nodes.Element;
import org.jsoup.select.Elements;

/** Convert Wikidot components into safe terminal-native equivalents. */
final class ReaderComponents {
    private static final String WIKI="scp-wiki-cn.wikidot.com";
    private static final Set<String> MEDIA_HOSTS=new HashSet<>();
    static { MEDIA_HOSTS.add(WIKI);MEDIA_HOSTS.add("scp-wiki-cn.wdfiles.com");MEDIA_HOSTS.add("scp-wiki.wdfiles.com"); }
    private ReaderComponents(){}

    static void convert(Element body){
        convertCollapsibles(body);
        convertMediaAndUnsupported(body);
        for(Element tabs:body.select(".yui-navset")){
            Element nav=childClass(tabs,"yui-nav"), content=childClass(tabs,"yui-content");
            if(nav==null||content==null)continue;
            Elements labels=nav.children(), panels=content.children();
            if(labels.isEmpty()||labels.size()!=panels.size())continue;
            tabs.addClass("scip-reader-tabs");nav.addClass("scip-reader-tabs-nav");content.addClass("scip-reader-tabs-content");
            for(int i=0;i<labels.size();i++){
                Element li=labels.get(i);String label=li.text();boolean selected=li.hasClass("selected");li.empty();
                li.appendElement("span").text(label.isEmpty()?"标签 "+(i+1):label);
                if(selected)li.addClass("scip-reader-selected");
            }
        }
        for(Element ref:body.select("a.footnoteref[id]")){
            String id=ref.id();if(id.matches("footnoteref-[0-9]+"))ref.attr("href","#footnote-"+id.substring(12));
        }
        for(Element note:body.select(".footnote-footer[id]")){
            String id=note.id(),target=childTag(note,"a")!=null?childTag(note,"a").attr("href"):"";
            if(id.matches("footnote-[0-9]+"))note.attr("data-footnote-target",target);
        }
        for(Element e:body.select("[class]")){
            String kept="";
            for(String name:new String[]{"scip-reader-tabs","scip-reader-tabs-nav","scip-reader-tabs-content","scip-reader-selected","scip-reader-component","scip-reader-media"})if(e.hasClass(name))kept+=(kept.isEmpty()?"":" ")+name;
            if(kept.isEmpty())e.removeAttr("class");else e.attr("class",kept);
        }
    }

    private static void convertMediaAndUnsupported(Element root){
        for(Element e:new ArrayList<>(root.select("video,audio"))){
            String src=mediaSource(e);e.empty();e.addClass("scip-reader-media");e.attr("controls","");e.attr("preload","metadata");
            if(src!=null){e.attr("src",src);e.attr("aria-label","原文媒体");}
            else e.appendElement("span").text("［原文媒体地址不可安全读取］");
        }
        for(Element e:new ArrayList<>(root.select("iframe,object,embed,form,canvas"))){
            if(e.parent()==null)continue;
            Element box=new Element("div").addClass("scip-reader-component");
            String tag=e.tagName(),src=e.hasAttr("src")?e.absUrl("src"):e.hasAttr("data")?e.absUrl("data"):e.hasAttr("action")?e.absUrl("action"):"";
            String label=tag.equals("form")?"［原文交互表单已转为安全占位，不提交外部数据］":tag.equals("canvas")?"［原文画布组件无法在重排版中复现］":"［原文嵌入组件已转为安全占位］";
            box.appendElement("span").text(label);
            if(safeLink(src))box.appendElement("a").attr("href",src).text("查看组件资源");
            e.replaceWith(box);
        }
    }
    private static String mediaSource(Element e){
        String src=e.hasAttr("src")?e.absUrl("src"):e.hasAttr("data-src")?e.absUrl("data-src"):"";
        if(!safeLink(src)){
            Element child=childTag(e,"source");src=child==null?"":child.absUrl("src");
        }
        return safeLink(src)?src:null;
    }
    private static boolean safeLink(String raw){
        try{URI u=URI.create(raw);return "https".equals(u.getScheme())&&MEDIA_HOSTS.contains(u.getHost())&&u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443);}catch(Exception e){return false;}
    }
    private static void convertCollapsibles(Element root){
        List<Element> blocks=new ArrayList<>(root.select(".collapsible-block"));
        for(Element block:blocks){
            if(block.parent()==null)continue;
            Element folded=childClass(block,"collapsible-block-folded"),unfolded=childClass(block,"collapsible-block-unfolded"),content=childClass(unfolded,"collapsible-block-content");
            if(content==null)continue;
            Element detail=new Element("details"),summary=detail.appendElement("summary");detail.id(block.id());
            String label=folded==null?"":folded.text().trim();if(label.isEmpty()){Element close=childClass(unfolded,"collapsible-block-unfolded-link");label=close==null?"":close.text().trim();}
            summary.text(label.isEmpty()?"展开附录":label);
            String foldedStyle=folded==null?"":folded.attr("style").replaceAll("\\s+",""),unfoldedStyle=unfolded==null?"":unfolded.attr("style").replaceAll("\\s+","");
            if(folded==null||foldedStyle.contains("display:none")||!unfoldedStyle.contains("display:none"))detail.attr("open","");
            detail.appendChildren(content.childNodesCopy());block.replaceWith(detail);convertCollapsibles(detail);
        }
    }
    private static Element childClass(Element parent,String className){if(parent==null)return null;for(Element child:parent.children())if(child.hasClass(className))return child;return null;}
    private static Element childTag(Element parent,String tagName){if(parent==null)return null;for(Element child:parent.children())if(child.tagName().equals(tagName))return child;return null;}
}
