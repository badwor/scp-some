from pathlib import Path


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 173', 'versionCode 174')
edit(gradle, "versionName '0.9.83'", "versionName '0.9.84'")

rooms = Path('app/src/main/assets/reading-rooms.js')
anchor = '''    function decorate(id){
        library.dataset.room=id;intro.hidden=id==='library';'''
replacement = '''    const roomDirectory={
        stories:[['30days','叁拾日后','故事原页 · 基金会故事'],['so-that-is-teacher','所以为师','故事原页 · 基金会故事']],
        top:[['scp-cn-2000','SCP-CN-2000 / Wanderers','中文分部 · 评分索引'],['scp-cn-002','SCP-CN-002 / 无罪论','中文分部 · 评分索引'],['scp-cn-054','SCP-CN-054 / 遗忘之湖','中文分部 · 评分索引'],['scp-049','SCP-049 / 瘟疫医生','英文项目 · 中文译文'],['scp-173','SCP-173 / 雕像','英文项目 · 中文译文']]
    };
    function renderRoomDirectory(id){
        if(!roomDirectory[id])return;
        list.replaceChildren();
        roomDirectory[id].forEach(([slug,label,note],i)=>{
            const b=el('button','');const index=el('span',(id==='stories'?'TALES / ':'TOP / ')+String(i+1).padStart(2,'0'),'room-id');
            b.append(index,el('span',label),el('small',note));b.onclick=()=>openWiki(slug,label);list.append(b);
        });
    }
    function decorate(id){
        library.dataset.room=id;intro.hidden=id==='library';
        if(id==='stories'||id==='top')renderRoomDirectory(id);'''
edit(rooms, anchor, replacement)
# The old decorate body adds metadata to the old online index buttons. Skip that block for the rebuilt directories.
edit(rooms, "        const buttons=[...list.querySelectorAll('button')];\n        if(id==='library'||!buttons.length||list.querySelector('.room-id'))return;", "        const buttons=[...list.querySelectorAll('button')];\n        if(id==='library'||id==='stories'||id==='top'||!buttons.length||list.querySelector('.room-id'))return;")

workflow = Path('.github/workflows/android-signed.yml')
text = workflow.read_text(encoding='utf-8')
text = text.replace('          python3 scripts/apply-room-directory-layout.py\n', '          python3 scripts/apply-room-directory-layout.py\n          python3 scripts/apply-room-directory-content.py\n', 1)
text = text.replace("versionCode='173' versionName='0.9.83'", "versionCode='174' versionName='0.9.84'", 1)
text = text.replace("assert 'room-fly-in' in terminal and 'flyRoomRows' in terminal and 'TALES / ' in terminal and 'TOP / ' in terminal", "assert 'room-fly-in' in terminal and 'flyRoomRows' in terminal and 'TALES / ' in terminal and 'TOP / ' in terminal and 'roomDirectory' in terminal", 1)
workflow.write_text(text, encoding='utf-8')

assert 'roomDirectory' in rooms.read_text(encoding='utf-8')
print('Room directory content: stories and top no longer expose raw index pages; both render local archive-style rows')
