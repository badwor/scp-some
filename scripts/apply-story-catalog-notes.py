from pathlib import Path

# Run after apply-story-paper.py; refine metadata without changing any entries.
p = Path('scripts/bundle-room-catalog.py')
s = p.read_text(encoding='utf-8')
start = s.index("        if kind!='rank':\n            parent=", s.index('        entry=[slug,title[:240],score]'))
end = s.index('        rows.setdefault(slug,entry)', start)
s = s[:start] + '''        if kind!='rank':
            parent=a.find_parent(['li','p','dt','td'])
            desc=''
            if parent and kind=='featured' and parent.find('a', href=True) is a:
                notes=None
                if parent.name=='li':
                    notes=parent.find(['ul','ol'],recursive=False)
                elif parent.name=='p':
                    node=parent.find_next_sibling()
                    if node and node.name in ('ul','ol'):
                        notes=node
                first=notes.find('li',recursive=False) if notes else None
                if first and not first.find(['ul','ol']):
                    desc=first.get_text(' ',strip=True)
            if parent and not desc and not parent.find(['ul','ol']):
                text=parent.get_text(' ',strip=True)
                tail=text[len(title):].strip(' —–·:：|') if text.startswith(title) else ''
                labeled=re.match(r'^(?:故事简介|簡介|简介|梗概|摘要)[：:] *(.+)',tail)
                if labeled:
                    desc=labeled[1]
                elif kind=='featured' and parent.name in ('dt','td') and not tail:
                    node=parent.find_next_sibling()
                    if node and node.name in ('dd','td') and not node.find(['ul','ol']):
                        desc=node.get_text(' ',strip=True)
            if len(desc)>=8 and not re.match(r'^(?:作者|譯者|译者|翻[译譯]|校[对對]|[Bb]y[ :：])',desc):
                entry.append(re.match(r'.+?[。！？](?:[”」』]|$)?|.+',desc.replace(chr(10),' '))[0][:200])
''' + s[end:]
old = r"replace('<','\u003c')"
assert s.count(old) == 1
s = s.replace(old, r"replace('<','\\u003c')")
p.write_text(s, encoding='utf-8')
