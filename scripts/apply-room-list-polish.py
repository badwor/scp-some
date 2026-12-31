from pathlib import Path


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 171', 'versionCode 172')
edit(gradle, "versionName '0.9.81'", "versionName '0.9.82'")

home = Path('index.html')
# The room pages now own their list reveal. Do not let the generic home row printer
# compete for opacity or leave a half-finished transition over the directory.
edit(home, ' stopPrint();if(!canMove())return;\n const home=root===$(\'home\'),room=root===$(\'library\'),animations=[]', " stopPrint();if(root===$(\'library\')||!canMove())return;\n const home=root===$(\'home\'),room=root===$(\'library\'),animations=[]")

rooms = Path('app/src/main/assets/reading-rooms.js')
# Disable the unfinished card/loading route for these two index pages. Their links
# remain normal links; the stable directory animation is applied after navigation.
anchor = "    // Use the drawer as the entry trigger; coming back from a list or article is not a new entry."
insert = r'''    const roomFlyStyle=document.createElement('style');roomFlyStyle.textContent=`
@media(prefers-reduced-motion:no-preference){
 body.motion #library[data-room=stories] .room-fly-in,body.motion #library[data-room=top] .room-fly-in{animation:room-fly-in 280ms cubic-bezier(.16,.86,.24,1) var(--room-delay,0ms) both}
 @keyframes room-fly-in{from{opacity:0;transform:translate3d(24px,10px,0)}to{opacity:1;transform:none}}
}
`;document.head.append(roomFlyStyle);
    const oldRoomCard=openRoomCard;
    openRoomCard=(card,action,event)=>{event?.preventDefault();action.call(card,event);};
    showRoomLoading=()=>{};stopRoomLoading=()=>{};
    function flyRoomRows(id){
        if(id!=='stories'&&id!=='top')return;
        const nodes=[...library.querySelectorAll('.back,#category,.room-intro,#source,#lookup,#links > .room-shelf,#links > button,#online > small')]
            .filter(n=>!n.hidden&&n.getBoundingClientRect().height);
        nodes.forEach((n,i)=>{
            n.classList.remove('room-fly-in');n.style.removeProperty('--room-delay');void n.offsetWidth;
            n.style.setProperty('--room-delay',Math.min(i*42,320)+'ms');n.classList.add('room-fly-in');
            n.addEventListener('animationend',e=>{if(e.animationName==='room-fly-in'){n.classList.remove('room-fly-in');n.style.removeProperty('--room-delay');}},{once:true});
        });
    }
'''
edit(rooms, anchor, insert + anchor)
edit(rooms, "if(data[id]){decorate(id);if(shouldPlay)play(id);if(shouldPlay&&(id==='stories'||id==='top'))setTimeout(()=>{if(!library.hidden&&library.dataset.room===id)showRoomLoading(id,620);},1750);}", "if(data[id]){decorate(id);if(shouldPlay)play(id);if(shouldPlay&&(id==='stories'||id==='top'))setTimeout(()=>{if(!library.hidden&&library.dataset.room===id)flyRoomRows(id);},1140);}")

workflow = Path('.github/workflows/android-signed.yml')
text = workflow.read_text(encoding='utf-8')
text = text.replace('          python3 scripts/apply-room-return-fix.py\n', '          python3 scripts/apply-room-return-fix.py\n          python3 scripts/apply-room-list-polish.py\n', 1)
text = text.replace("versionCode='171' versionName='0.9.81'", "versionCode='172' versionName='0.9.82'", 1)
text = text.replace("assert 'room-loading' in terminal and 'room-card-mask' in terminal and '__roomCardReturn' in terminal", "assert 'room-fly-in' in terminal and 'flyRoomRows' in terminal", 1)
workflow.write_text(text, encoding='utf-8')

assert 'flyRoomRows' in rooms.read_text(encoding='utf-8')
print('Room list polish: removed rounded/loading route and added stable staggered row fly-in for tales and top')
