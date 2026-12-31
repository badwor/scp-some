from pathlib import Path
from html import escape
import json,re

# Order and routes checked against the Chinese SCP Wiki top navigation.
entries=[
 ('about-the-scp-foundation','关于基金会'),
 ('groups-of-interest','相关组织'),
 ('object-classes','项目等级'),
 ('personnel-and-character-dossier','职员档案'),
 ('security-clearance-levels','安保许可等级'),
 ('secure-facilities-locations','安保设施'),
 ('task-forces','机动特遣队'),
 ('departments','基金会部门'),
 ('groups-of-interest-cn','中国相关组织'),
 ('secure-facilities-locations-cn','中国分部设施'),
 ('task-forces-cn','中国分部机动特遣队'),
]
p=Path('index.html');s=p.read_text(encoding='utf-8')
s,n=re.subn(r'(<button\b[^>]*data-page="top"[^>]*>[^<]*</button>)',lambda m:m[0]+'<button data-page="lore">SCP 背景设定</button>',s)
assert n==1,'Missing TOP menu item'
rows=''.join(f'<button type="button" data-lore-slug="{slug}"><span class="room-id">LORE / {i:02d}</span><span class="lore-title">{escape(title)}</span><small>背景资料 · SCP 基金会中文分部</small></button>' for i,(slug,title) in enumerate(entries,1))
section='''<section class="page" id="lore" hidden aria-labelledby="lore-heading">
<button class="plain back" type="button">← 返回首页</button>
<h2 id="lore-heading">SCP 背景设定</h2>
<p><small id="lore-source">背景资料 · 11 条 · SCP 基金会中文分部</small></p>
<div id="lore-links">'''+rows+'''</div>
</section>
'''
s,n=re.subn(r'(<section\b[^>]*id="settings"[^>]*>)',lambda m:section+m[0],s)
assert n==1,'Missing settings section anchor'
p.write_text(s,encoding='utf-8')

p=Path('app/src/main/assets/reading-rooms.js');s=p.read_text(encoding='utf-8')
# Add the new page to the exact selectors used by the stories directory.
ext={
 '#library[data-room=stories] #links':'#lore-links',
 '#library[data-room=stories] #links button':'#lore-links button',
 '#library[data-room=stories] #links button:hover':'#lore-links button:hover',
 '#library[data-room=stories] #links button small':'#lore-links button small',
 '#library[data-room=stories] .room-id':'#lore-links .room-id',
 '#library[data-room=stories] #source':'#lore-source',
}
for source,alias in ext.items():
    anchor=source+','
    assert s.count(anchor)==1,anchor
    s=s.replace(anchor,alias+','+anchor,1)
# The same staggered Web Animations helper now serves all three directories.
old='''        if(!roomDirectory[id]||!canMove())return;
        let slot=0;
        for(const item of [...list.children].slice(from)){'''
new='''        if(!roomDirectory[id])return;
        flyArchiveRows(list,from);
    }
    function flyArchiveRows(container,from=0){
        if(!canMove())return;
        let slot=0;
        for(const item of [...container.children].slice(from)){'''
assert s.count(old)==1,'Missing archive row animation anchor'
s=s.replace(old,new,1)
anchor='    // Use the drawer'
assert s.count(anchor)==1
s=s.replace(anchor,'''    const lore=document.getElementById('lore'),loreLinks=document.getElementById('lore-links');
    document.head.append(el('style','#lore-links .room-id,#lore-links button small{display:block}'));
    loreLinks.addEventListener('click',e=>{
        const row=e.target.closest('button[data-lore-slug]');
        if(row&&loreLinks.contains(row))openWiki(row.dataset.loreSlug,row.querySelector('.lore-title').textContent);
    });
    function showLore(id){if(id==='lore'&&!lore.hidden)flyArchiveRows(loreLinks);}
'''+anchor,1)
# Wrap after the existing drawer/section logic, keeping its original back behavior.
s+='''
;(()=>{
 const prev=show,page=$('lore'),list=$('lore-links');
 show=function(id,...args){
   const out=prev.call(this,id,...args);
   if(id==='lore'&&!page.hidden)window.__flyLoreRows();
   return out;
 };
})();
'''
s=s.replace("function showLore(id){if(id==='lore'&&!lore.hidden)flyArchiveRows(loreLinks);}","window.__flyLoreRows=()=>{if(!lore.hidden)flyArchiveRows(loreLinks);};",1)
p.write_text(s,encoding='utf-8')

t=Path('scripts/check-room-directory.py');s=t.read_text(encoding='utf-8')
mark=" $('room-regression').textContent='PASS';"
assert s.count(mark)==1
check=''' for(const motion of [false,true]){
   prefs.motion=motion;apply();$('menu').click();
   const entry=nav.querySelector('[data-page=lore]');entry.click();
   for(const a of nav.getAnimations())if(!(a instanceof CSSAnimation))a.finish();
   await tick();
   const lore=$('lore'),rows=[...$('lore-links').children],expected=__ARCHIVE_EXPECTED__;
   ok(!lore.hidden&&$('home').hidden&&entry.getAttribute('aria-current')==='page','lore route');
   ok(rows.length===expected.length,'lore route count');
   ok(rows[0].getAnimations().some(a=>a.effect.getTiming().duration===260)===motion,'lore row motion');
   rows.forEach((b,i)=>{const [slug,title]=expected[i], before=routes.length;
     ok(b.dataset.loreSlug===slug&&b.querySelector('.lore-title').textContent===title,'wrong official lore index '+i);
     b.click();ok(routes.length===before+1&&routes.at(-1)===slug,'wrong lore dispatch '+i);
   });
   lore.querySelector('.back').click();$('skip').click();await tick();
   ok(lore.hidden&&!$('home').hidden,'lore back to home');
 }
'''.replace('__ARCHIVE_EXPECTED__',json.dumps(entries,ensure_ascii=False))
t.write_text(s.replace(mark,check+mark,1),encoding='utf-8')
