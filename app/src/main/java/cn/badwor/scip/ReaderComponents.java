package cn.badwor.scip;

import org.jsoup.nodes.Element;
import org.jsoup.select.Elements;

/** Convert known component structures, never evaluating the source page's code. */
final class ReaderComponents {
    private ReaderComponents(){}
    static void convert(Element body){
        for(Element e:body.select("iframe,object,embed,form,video,audio,canvas")){
            if(e.parent()==null)continue;
            e.replaceWith(new Element("span").text("［原文包含此阅读器暂不支持的嵌入组件］"));
        }
        for(Element block:body.select(".collapsible-block")){
            Element folded=block.selectFirst(":scope > .collapsible-block-folded");
            Element unfolded=block.selectFirst(":scope > .collapsible-block-unfolded");
            Element content=unfolded==null?null:unfolded.selectFirst(":scope > .collapsible-block-content");
            if(content==null)continue;
            Element detail=new Element("details"), title=detail.appendElement("summary");
            detail.id(block.id());
            String label=folded==null?"":folded.text().trim();
            if(label.isEmpty()){
                Element close=unfolded.selectFirst(":scope > .collapsible-block-unfolded-link");
                label=close==null?"":close.text().trim();
            }
            title.text(label.isEmpty()?"展开附录":label);
            if(folded==null||folded.attr("style").replaceAll("\\s+","").contains("display:none")||!unfolded.attr("style").replaceAll("\\s+","").contains("display:none"))detail.attr("open","");
            detail.appendChildren(content.childNodesCopy());
            block.replaceWith(detail);
            convertCollapsibleDescendants(detail);
        }
        for(Element tabs:body.select(".yui-navset")){
            Element nav=tabs.selectFirst(":scope > .yui-nav"), content=tabs.selectFirst(":scope > .yui-content");
            if(nav==null||content==null)continue;
            Elements labels=nav.children(), panels=content.children();
            if(labels.isEmpty()||labels.size()!=panels.size())continue;
            tabs.addClass("scip-reader-tabs");nav.addClass("scip-reader-tabs-nav");content.addClass("scip-reader-tabs-content");
            for(int i=0;i<labels.size();i++){
                Element li=labels.get(i);
                String label=li.text();boolean selected=li.hasClass("selected");li.empty();
                li.appendElement("span").text(label.isEmpty()?"标签 "+(i+1):label);
                if(selected)li.addClass("scip-reader-selected");
            }
        }
        for(Element ref:body.select("a.footnoteref[id]")){
            String id=ref.id();
            if(id.matches("footnoteref-[0-9]+"))ref.attr("href","#footnote-"+id.substring(12));
        }
        for(Element note:body.select(".footnote-footer[id]")){
            String id=note.id();Element link=note.selectFirst(":scope > a");
            if(link!=null&&id.matches("footnote-[0-9]+"))link.attr("href","#footnoteref-"+id.substring(9));
        }
        for(Element e:body.select("[class]")){
            String kept="";
            for(String name:new String[]{"scip-reader-tabs","scip-reader-tabs-nav","scip-reader-tabs-content","scip-reader-selected"})if(e.hasClass(name))kept+=(kept.isEmpty()?"":" ")+name;
            if(kept.isEmpty())e.removeAttr("class");else e.attr("class",kept);
        }
    }
    private static void convertCollapsibleDescendants(Element detail){
        // The outer pass iterates a snapshot; keep the original nested nodes in that snapshot.
    }
}
