from pathlib import Path


def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 172', 'versionCode 173')
edit(gradle, "versionName '0.9.82'", "versionName '0.9.83'")

rooms = Path('app/src/main/assets/reading-rooms.js')
anchor = "    const roomFlyStyle=document.createElement('style');roomFlyStyle.textContent=`"
insert = r'''    const directoryStyle=document.createElement('style');directoryStyle.textContent=`
/* Tales and TOP use the same dense directory grammar as the project archive. */
#library[data-room=stories] .room-intro,#library[data-room=top] .room-intro{display:none!important}
#library[data-room=stories] .room-shelf,#library[data-room=top] .room-shelf{display:none!important}
#library[data-room=stories] #links,#library[data-room=top] #links{display:grid;gap:8px;margin:16px 0 22px}
#library[data-room=stories] #links button,#library[data-room=top] #links button{display:block;min-height:68px;padding:12px 14px;border:1px solid var(--edge);border-inline-start:3px solid var(--ink);border-radius:8px;background:var(--panel);box-shadow:none;text-align:left}
#library[data-room=stories] #links button:hover,#library[data-room=top] #links button:hover{background:color-mix(in srgb,var(--panel),var(--ink) 7%);transform:translateX(2px)}
#library[data-room=stories] .room-id,#library[data-room=top] .room-id{margin:0 0 3px;color:var(--ink);font:11px/1.4 monospace;letter-spacing:.13em}
#library[data-room=stories] #links button small,#library[data-room=top] #links button small{margin-top:3px;color:var(--muted);font-size:12px;line-height:1.45}
#library[data-room=stories] #source,#library[data-room=top] #source{letter-spacing:.06em}
`;document.head.append(directoryStyle);
'''
edit(rooms, anchor, insert + anchor)
# Give every visible entry a stable archive-style serial, rather than the old mixed labels.
old = "index.textContent=id==='stories'?(i<2?'INDEX / 0'+(i+1):'卷宗 / 0'+(i-1)):(i===0?'官网榜单':'检索工具');b.prepend(index);"
new = "index.textContent=(id==='stories'?'TALES / ':'TOP / ')+String(i+1).padStart(2,'0');b.prepend(index);"
edit(rooms, old, new)

workflow = Path('.github/workflows/android-signed.yml')
text = workflow.read_text(encoding='utf-8')
text = text.replace('          python3 scripts/apply-room-list-polish.py\n', '          python3 scripts/apply-room-list-polish.py\n          python3 scripts/apply-room-directory-layout.py\n', 1)
text = text.replace("versionCode='172' versionName='0.9.82'", "versionCode='173' versionName='0.9.83'", 1)
text = text.replace("assert 'room-fly-in' in terminal and 'flyRoomRows' in terminal", "assert 'room-fly-in' in terminal and 'flyRoomRows' in terminal and 'TALES / ' in terminal and 'TOP / ' in terminal", 1)
workflow.write_text(text, encoding='utf-8')

assert 'TALES / ' in rooms.read_text(encoding='utf-8')
print('Room directory layout: tales and top are dense project-style numbered entries, not decorative cards')
