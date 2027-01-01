"""Wire cached index refresh into the generated Android pages, without changing reader routes."""
from pathlib import Path

assets=Path('app/src/main/assets')
cache=(assets/'directory-cache.js').read_text(encoding='utf-8')

def edit(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new,1)

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
old='if(HOME.equals(r.getUrl().toString()))return asset("index.html");'
s=edit(s,old,'''String url=r.getUrl().toString();
                if(HOME.equals(url))return asset("index.html");
                String directory=BASE+"room-directory/";
                if(!r.isForMainFrame()&&"GET".equals(r.getMethod())&&url.startsWith(directory))
                    return RoomDirectory.load(url.substring(directory.length()));''')
p.write_text(s,encoding='utf-8')

p=assets/'catalog.html';s=p.read_text(encoding='utf-8')
s=edit(s,'<script id="bundled-catalog"','<script>'+cache+'</script>\n<script id="bundled-catalog"')
a=s.index('function load(force)');b=s.index("$('refresh').onclick",a)
s=s[:a]+'''function load(force){
 var s=selected,key='index:'+s,seq=++epoch,prev=ScipDirectoryCache.read(key,valid),offline=bundled[s],known=read('volumes:'+base);
 var chosen=prev&&(!valid(offline)||prev.time>=(offline.updatedAt||0))?prev:null;
 var data=chosen?chosen.data:offline,time=chosen?chosen.time:(offline&&offline.updatedAt);
 var label=chosen?'上次同步目录':'应用内置目录';
 options(Array.isArray(known)?known:[]);
 $('scope').textContent=special?'来源：'+(/-cn$/.test(s)?'中文原创':'原站译文'):'当前：系列 '+number(s)+' · '+pad((number(s)-1)*1000||1)+'–'+pad(number(s)*1000-1);
 $('source').href=origin+s;
 if(valid(data)){status=ScipDirectoryCache.describe(label,time);apply(data);}
 else{rows=[];$('range').value='';status='暂无本地目录，可刷新或编号直达';render();}
 $('refresh').disabled=false;
 if(!force&&valid(data)&&!ScipDirectoryCache.expired(time))return;
 $('refresh').disabled=true;status=(valid(data)?ScipDirectoryCache.describe(label,time)+' · ':'')+'正在同步目录…';updateHint();
 ScipDirectoryCache.fetchIndex('/catalog-data/'+encodeURIComponent(s)).then(function(d){
   if(seq!==epoch)return;if(!valid(d))throw Error('目录格式异常');
   var now=Date.now(),saved=ScipDirectoryCache.save(key,now,d);
   if(Array.isArray(d.volumes)){var existing=Array.isArray(known)?known:[];var merged=existing.concat(d.volumes);save('volumes:'+base,merged.filter(function(v,i){return merged.indexOf(v)===i}));options(merged);}
   status=ScipDirectoryCache.describe('在线目录已同步',now)+(saved?'':' · 本次会话有效');apply(d);$('refresh').disabled=false;
 }).catch(function(){if(seq!==epoch)return;status=rows.length?'同步失败 · '+ScipDirectoryCache.describe(label,time):'目录暂不可用 · 可重试或编号直达';updateHint();$('refresh').disabled=false;});
}
function updateHint(){ $('hint').textContent=status+(rows.length?' · '+rows.length+' 条':''); }
'''+s[b:]
# Keep the current list, search and pagination during refresh or failure.
s=edit(s," if(valid(data)){status=ScipDirectoryCache.describe(label,time);apply(data);}"," if(valid(data)){status=ScipDirectoryCache.describe(label,time);if(!force||!rows.length)apply(data);}")
p.write_text(s,encoding='utf-8')

p=assets/'reading-rooms.js';s=p.read_text(encoding='utf-8')
s=cache+'\n'+s
old="    const snapshot=JSON.parse(document.getElementById('room-catalog-data').textContent);"
s=edit(s,old,old+'''
    const bundledTime=Number(document.getElementById('room-catalog-data').dataset.updatedAt)||0;
    const indexKey=key=>'scip:room-index:v1:'+key;
    const times={}, labels={}, running={};
    const validIndex=(key,data)=>Array.isArray(data)&&data.length>=8&&data.length<=4000&&data.every(row=>Array.isArray(row)&&row.length>=3&&row.length<=4&&typeof row[0]==='string'&&/^[a-z0-9][a-z0-9-]{0,99}$/.test(row[0])&&typeof row[1]==='string'&&row[1].length>0&&row[1].length<=240&&(key.startsWith('top-')?Number.isInteger(row[2]):row[2]===null)&&(row.length===3||(typeof row[3]==='string'&&row[3].length<=200)));
    const original={...snapshot};
    let refreshBusy=false;
    for(const key of Object.keys(snapshot)){
        const saved=ScipDirectoryCache.read(indexKey(key),data=>validIndex(key,data));
        if(saved&&(!snapshot[key].length||saved.time>=bundledTime)){snapshot[key]=saved.data;times[key]=saved.time;labels[key]='上次同步目录';}
    }
    const refresh=el('button','刷新目录','plain'),stamp=el('small','');
    refresh.type='button';stamp.setAttribute('role','status');
    const tools=el('div','','room-cache-tools');tools.hidden=true;tools.append(refresh,stamp);list.before(tools);
    document.head.append(el('style','.room-cache-tools{display:flex;align-items:center;flex-wrap:wrap;gap:4px 12px;margin:8px 0}.room-cache-tools button{width:auto}.room-cache-tools small{overflow-wrap:anywhere}'));
    function statusLine(key,prefix=''){
        const rows=snapshot[key]||[];
        stamp.textContent=prefix+(rows.length?ScipDirectoryCache.describe(labels[key]||'应用内置目录',times[key]||bundledTime):'暂无可用目录');
        refresh.disabled=refreshBusy;
    }
    refresh.onclick=async()=>{
        if(!section)return;
        const {key}=section;
        if(refreshBusy)return;
        refreshBusy=true;
        running[key]=true;statusLine(key,'正在刷新 · ');
        let note='刷新失败 · ';
        try{
            const result=await ScipDirectoryCache.fetchIndex('/room-directory/'+key);
            if(!validIndex(key,result.rows))throw Error('invalid directory');
            if(key.startsWith('top-')&&key!=='top-all'){
                for(const rows of [original['top-all'],snapshot['top-all']]){
                    const overall=new Set((rows||[]).map(r=>r[0]));
                    if(overall.size===result.rows.length&&result.rows.every(r=>overall.has(r[0])))throw Error('unfiltered ranking');
                }
            }
            const desc=new Map();
            for(const group of [original,snapshot])for(const k of ['cn-original','translated','featured',key]){
                for(const r of group[k]||[])if(r[3])desc.set(r[0],r[3]);
            }
            const rows=result.rows.map(r=>r.length===3&&desc.has(r[0])?[...r,desc.get(r[0])]:r);
            const now=Date.now();snapshot[key]=rows;times[key]=now;
            labels[key]=ScipDirectoryCache.save(indexKey(key),now,rows)?'在线目录已同步':'在线目录已同步（本次会话）';
            note='';
            if(section&&section.key===key&&!library.hidden){
                const y=window.scrollY,target=Math.max(shown,40);list.replaceChildren();shown=0;
                while(shown<target&&shown<rows.length)appendRows(false);
                more.hidden=shown>=rows.length;
                source.textContent='中文维基 · '+rows.length+' 条';window.scrollTo(0,y);
            }
        }catch(e){/* Keep the last usable list. */}
        finally{refreshBusy=false;delete running[key];if(section&&!library.hidden)statusLine(section.key,section.key===key?note:'');}
    };''')
s=edit(s,'        window.scrollTo(0,0);appendRows();','        tools.hidden=false;statusLine(key,running[key]?\'正在刷新 · \':\'\');\n        window.scrollTo(0,0);appendRows();\n        if(ScipDirectoryCache.expired(times[key]||bundledTime))refresh.onclick();')
s=edit(s,'    function appendRows(){','    function appendRows(animate=true){')
s=edit(s,'more.hidden=shown>=entries.length;flyRoomRows(id,from);','more.hidden=shown>=entries.length;if(animate!==false)flyRoomRows(id,from);')
s=edit(s,'section=null;more.hidden=true;','section=null;more.hidden=true;tools.hidden=true;')
p.write_text(s,encoding='utf-8')
