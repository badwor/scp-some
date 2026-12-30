from pathlib import Path
root=Path('.')
main=root/'app/src/main/java/cn/badwor/scip/MainActivity.java'
s=main.read_text()
# Replace the malformed inline style construction with a JavaScript string assembled safely.
start=s.index('        if(reader.getVisibility()==View.VISIBLE)reader.evaluateJavascript(')
end=s.index('\n    }',start)
s=s[:start]+'''        if(reader.getVisibility()==View.VISIBLE){
            String bgCss=alert?"#000":ThemeState.css(theme,"bg");
            String inkCss=alert?"#e1d7d5":ThemeState.css(theme,"ink");
            String shade=alert?"block":"none";
            String jsReader="(()=>{let s=document.getElementById('scip-theme');if(!s){s=document.createElement('style');s.id='scip-theme';document.head.appendChild(s)}s.textContent=`body{background:"+bgCss+" !important;color:"+inkCss+" !important}body:after{content:'';display:"+shade+";position:fixed;inset:0;pointer-events:none;z-index:2147483647;background:radial-gradient(ellipse at center,transparent 28%,#0005 100%)}`;})()";
            reader.evaluateJavascript(jsReader,null);
        }'''+s[end:]
main.write_text(s)
