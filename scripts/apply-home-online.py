from pathlib import Path

online=Path('app/src/main/java/cn/badwor/scip/OnlineSources.java')
s=online.read_text(encoding='utf-8')
if 'java.util.concurrent.ThreadLocalRandom' not in s:s=s.replace('import org.json.*;','import org.json.*;\nimport java.util.concurrent.ThreadLocalRandom;')
s=s.replace('}catch(Exception e){return out.put("online",false);}\n    }\n}', '}catch(Exception e){try{out.put("online",false);}catch(Exception ignored){}return out;}\n    }\n}')
online.write_text(s,encoding='utf-8')

main=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=main.read_text(encoding='utf-8')
s=s.replace('OnlineSources.homeArticle("scp-173");','OnlineSources.homeArticle("scp-173",false);').replace('OnlineSources.homeArticle(random);','OnlineSources.homeArticle(random,true);')
main.write_text(s,encoding='utf-8')

h=Path('index.html');s=h.read_text(encoding='utf-8')
if '__onlineHomeApply' not in s:
    js='''<script>
window.__onlineHomeApply=function(featured,random){function put(id,data,label){var el=document.getElementById(id);if(!el||!data||data.online!==true)return;el.textContent='';var strong=document.createElement('strong'),small=document.createElement('small'),excerpt=document.createElement('span'),read=document.createElement('span');strong.textContent=data.title||'在线档案';small.textContent=(data.code||'ONLINE')+' · 官网在线';excerpt.className='excerpt';excerpt.textContent=data.excerpt||'正在读取在线档案摘要…';read.className='read';read.textContent='在线调阅 ↗';el.append(strong,small,excerpt,read);el.onclick=function(){location.assign(data.url)};el.setAttribute('aria-label',label+'：'+data.title)}put('latest',featured,'精选档案');put('random',random,'随机段落')};window.__onlineHomeRefresh=function(){if(window.ScipOnline&&document.getElementById('latest'))window.ScipOnline.refresh()};
</script>'''
    s=s.replace('</body>',js+'</body>',1);h.write_text(s,encoding='utf-8')
