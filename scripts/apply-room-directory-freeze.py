from pathlib import Path

def edit(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')

gradle = Path('app/build.gradle')
edit(gradle, 'versionCode 174', 'versionCode 175')
edit(gradle, "versionName '0.9.84'", "versionName '0.9.85'")
rooms = Path('app/src/main/assets/reading-rooms.js')
# show() already decorates synchronously after libraryView. Observing the list
# re-enters decorate(), which replaces the observed children and starves rendering.
edit(rooms, "    new MutationObserver(()=>{const id=library.dataset.room;if(data[id]&&!library.hidden)decorate(id);}).observe(list,{childList:true});\n", '')
edit(rooms, '''        list.replaceChildren();
        roomDirectory[id].forEach''', '''        const rows=document.createDocumentFragment();
        roomDirectory[id].forEach''')
edit(rooms, '''b.onclick=()=>openWiki(slug,label);list.append(b);
        });''', '''b.onclick=()=>openWiki(slug,label);rows.append(b);
        });
        list.replaceChildren(rows);''')
