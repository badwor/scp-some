from pathlib import Path

root=Path('app/src/main/java/cn/badwor/scip')

def edit(path,old,new):
    s=path.read_text(encoding='utf-8')
    assert s.count(old)==1,(path,old)
    path.write_text(s.replace(old,new,1),encoding='utf-8')

p=root/'OnlineSources.java'
edit(p,'''        catch(Exception e){
            android.util.Log.w("SCiP-Reader","Article request failed: "+e.getClass().getSimpleName()+": "+e.getMessage());
            String detail=e.getMessage();
            return articleError(detail!=null&&detail.startsWith("HTTP ")?"官网暂时返回 "+detail+"，请稍后重试。":"无法读取档案正文，请稍后重试。");
        }''','''        catch(Exception e){
            android.util.Log.w("SCiP-Reader","Article request failed: "+e.getClass().getSimpleName()+": "+e.getMessage(),e);
            String detail=e.getMessage(),kind=e.getClass().getSimpleName();
            String message;
            if(detail!=null&&detail.matches("HTTP [0-9]{3}"))message="官网返回 "+detail+"，正文读取失败。";
            else if(e instanceof java.net.UnknownHostException)message="网络/DNS 解析失败，请检查连接。";
            else if(e instanceof javax.net.ssl.SSLException)message="HTTPS/TLS 连接失败，请检查系统证书或网络代理。";
            else if("missing document".equals(detail)||"missing content".equals(detail))message="官网响应缺少标题或正文节点。";
            else if("unsafe article redirect".equals(detail)||"invalid host".equals(detail))message="官网跳转地址未通过安全校验。";
            else message="正文请求/解析失败（"+kind+"）。";
            return articleError(message);
        }''')

p=root/'MainActivity.java'
edit(p,'    void articleFailure(String text){readerBack();notice(text);}', '''    private void recordArticleFailure(String stage,String detail){
        if(terminal==null||isDestroyed())return;
        String path="未知档案";
        try{if(lastUrl!=null&&official(Uri.parse(lastUrl)))path=Uri.parse(lastUrl).getPath();}catch(Exception ignored){}
        String line="正文读取失败 / "+path+" / "+stage+" / "+(detail==null?"无详细信息":detail);
        terminal.evaluateJavascript("if(typeof record==='function')record("+JSONObject.quote(line)+")",null);
    }
    void articleFailure(String text){recordArticleFailure("article fetch / render",text);readerBack();notice(text);}''')
p=Path('app/src/main/assets/reader-page.html');s=p.read_text(encoding='utf-8')
edit(p,'完整体验请切回原站模式。','部分动态组件、自定义效果或嵌入媒体可能无法重现。')
print('Reader failures now retain an actionable diagnostic in the sidebar operation log')
