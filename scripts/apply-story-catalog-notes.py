from pathlib import Path
import runpy

p=Path('scripts/bundle-room-catalog.py')
s=p.read_text();i=s.index('            if parent and not (parent.name');j=s.index('        rows.setdefault(slug,entry)',i)
s=s[:i]+'''            desc=''
            if parent and kind=='featured' and parent.find('a',href=True) is a:
                notes=parent.find(['ul','ol'],recursive=False) if parent.name=='li' else parent.find_next_sibling() if parent.name=='p' else None
                first=notes.find('li',recursive=False) if notes and notes.name in ('ul','ol') else None
                if first and not first.find(['ul','ol']):desc=first.get_text(' ',strip=True)
            if parent and not desc and not parent.find(['ul','ol']):
                text=parent.get_text(' ',strip=True)
                tail=text[len(title):].strip(' —–·:：|') if text.startswith(title) else ''
                labeled=re.match(r'^(?:故事简介|簡介|简介|梗概|摘要)[：:] *(.+)',tail)
                if labeled:desc=labeled[1]
                elif kind=='featured' and parent.name in ('dt','td') and not tail:
                    node=parent.find_next_sibling()
                    if node and node.name in ('dd','td') and not node.find(['ul','ol']):desc=node.get_text(' ',strip=True)
            if len(desc)>=8 and not re.match(r'^(?:作者|譯者|译者|翻[译譯]|校[对對]|[Bb]y[ :：])',desc):
                entry.append(re.match(r'.+?[。！？](?:[”」』]|$)?|.+',desc.replace(chr(10),' '))[0][:200])
'''+s[j:]
old='replace('+repr('<')+','+chr(39)+chr(92)+'u003c'+chr(39)+')';assert s.count(old)==1
p.write_text(s.replace(old,old.replace(chr(92),chr(92)*2)))
for name in ('apply-story-return.py','apply-lore-briefing.py','apply-lore-transitions.py','apply-author-card.py','apply-embedded-webview.py'):
    runpy.run_path(str(Path(__file__).with_name(name)),run_name='__main__')
