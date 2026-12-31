from pathlib import Path

def edit(path, old, new):
    s=path.read_text(encoding='utf-8')
    assert s.count(old)==1, (path,old)
    path.write_text(s.replace(old,new),encoding='utf-8')

gradle=Path('app/build.gradle')
edit(gradle,'versionCode 175','versionCode 176')
edit(gradle,"versionName '0.9.85'","versionName '0.9.86'")
edit(Path('index.html'),'</body>','<script id="room-catalog-data" type="application/json">{}</script></body>')
p=Path('app/src/main/assets/reading-rooms.js')
s=p.read_text(encoding='utf-8')
a=s.index('    const roomDirectory='); b=s.index('    const splash=',a)
s=s[:a]+'''    const roomDirectory={stories:[['cn-original','中文原创 SCP 故事'],['translated','已译基金会故事'],['featured','精品原创故事']],top:[['top-all','原创总榜'],['top-scp','原创 SCP 排行'],['top-tale','原创故事排行'],['top-goi','原创 GoI 排行'],['top-month','本月排行']]};
    const back=library.querySelector('.back'), category=document.getElementById('category'), source=document.getElementById('source');
    const goHome=back.onclick;
    const snapshot=JSON.parse(document.getElementById('room-catalog-data').textContent);
    const more=el('button','加载更多','plain');more.type='button';more.hidden=true;list.after(more);
    let section=null,shown=0,categoryY=0;
    function row(label,note,index,action){
        const button=el('button','');button.type='button';
        button.append(el('span',index,'room-id'),el('span',label),el('small',note));button.onclick=action;return button;
    }
    function openCategory(id,key,label){
        categoryY=window.scrollY;section={id,key,label};shown=0;
        library.dataset.directory='entries';category.textContent=label;back.textContent='← 返回分类目录';
        list.replaceChildren();
        const rows=snapshot[key]||[];
        source.textContent=rows.length?'中文维基 · '+rows.length+' 条 · 目录快照':'目录暂不可用，未使用演示条目。';
        window.scrollTo(0,0);appendRows();
    }
    function appendRows(){
        if(!section)return;
        const {id,key}=section, entries=snapshot[key]||[],from=shown;
        const nodes=document.createDocumentFragment();
        for(const [slug,title,score] of entries.slice(shown,shown+40)){
            const i=++shown;
            nodes.append(row(title,score===null?'基金会故事 · 中文维基':'评分 '+score,(id==='top'?'#':'TALES / ')+String(i).padStart(2,'0'),()=>openWiki(slug,title)));
        }
        list.append(nodes);more.hidden=shown>=entries.length;flyRoomRows(id,from);
    }
    more.onclick=appendRows;
    function decorate(id){
        library.dataset.room=id;intro.hidden=true;section=null;more.hidden=true;
        delete library.dataset.directory;back.onclick=goHome;back.textContent='← 返回首页';
        const cats=roomDirectory[id];if(!cats)return;
        library.dataset.directory='categories';category.textContent=id==='stories'?'基金会故事':'评分最高';
        source.textContent='分类目录 · SCP 基金会中文分部';
        const nodes=document.createDocumentFragment();
        cats.forEach(([key,label],i)=>{const n=(snapshot[key]||[]).length;nodes.append(row(label,n?n+' 条 · 浏览目录':'目录暂不可用',(id==='stories'?'TALES / ':'TOP / ')+String(i+1).padStart(2,'0'),()=>openCategory(id,key,label)));});
        list.replaceChildren(nodes);
        back.onclick=e=>{if(!section){goHome.call(back,e);return;}const y=categoryY;decorate(id);window.scrollTo(0,y);};
    }
'''+s[b:]
p.write_text(s,encoding='utf-8')
edit(p,'if(reveal&&!library.hidden&&library.dataset.room===id)printRows(library,34);',
       "if(reveal&&!library.hidden&&library.dataset.room===id){if(roomDirectory[id])flyRoomRows(id);else printRows(library,34);}")
edit(p,"if(data[id]){decorate(id);if(shouldPlay)play(id);if(shouldPlay&&(id==='stories'||id==='top'))setTimeout(()=>{if(!library.hidden&&library.dataset.room===id)flyRoomRows(id);},1140);}",
       'if(data[id]){decorate(id);if(shouldPlay)play(id);}')
a='    function flyRoomRows(id){';s=p.read_text(encoding='utf-8'); i=s.index(a);j=s.index('    // Use the drawer',i)
s=s[:i]+'''    function flyRoomRows(id,from=0){
        if(!roomDirectory[id]||!canMove())return;
        let slot=0;
        for(const item of [...list.children].slice(from)){
            const r=item.getBoundingClientRect();if(!r.height||r.bottom<0||r.top>innerHeight+80)continue;
            item.animate([{opacity:0,transform:'translate3d(20px,9px,0)'},{opacity:1,transform:'none'}],{duration:260,delay:Math.min(slot++*37,295),easing:'cubic-bezier(.16,.86,.24,1)',fill:'backwards'});
        }
    }
'''+s[j:]
s=s.replace('/* Tales and TOP use the same dense directory grammar as the project archive. */','''/* Directory notes are rendered locally; never expose source-page chrome. */
#library[data-directory] #online > small{display:none}
#library[data-directory] #links + button{margin-bottom:18px}''')
p.write_text(s,encoding='utf-8')
# The former room transition remains unreachable; no category or entry opens a mask.
assert 'new MutationObserver' not in s
