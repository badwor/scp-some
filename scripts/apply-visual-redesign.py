from pathlib import Path

assets=Path('app/src/main/assets')
style=(assets/'visual-redesign.css').read_text(encoding='utf-8')

def add_style(path,marker):
    p=Path(path);s=p.read_text(encoding='utf-8')
    tag='<style id="scip-visual-redesign">'+style+'</style>'
    if tag in s:return
    assert s.count(marker)==1,(path,marker,s.count(marker))
    p.write_text(s.replace(marker,tag+marker,1),encoding='utf-8')

# Apply visual hierarchy only. Existing animation CSS and JavaScript stay untouched.
add_style('index.html','</head>')
add_style('app/src/main/assets/catalog.html','</head>')
add_style('app/src/main/assets/reader-page.html','</head>')
