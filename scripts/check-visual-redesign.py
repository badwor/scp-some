from pathlib import Path
import re

css=Path('app/src/main/assets/visual-redesign.css').read_text(encoding='utf-8')
# This pass may restyle the UI, but must not define or override any motion primitive.
assert not re.search(r'(?im)^\s*(?:animation(?:-[a-z-]+)?|transition(?:-[a-z-]+)?|@keyframes)\s*:',css)
assert 'SCP CODE' not in css and 'transition(' not in css
for selector in ('#home .intro{','#home #featuredBlock{','#global-search-results button{','#site-map{','#incident-actions{','#library[data-room=stories] #links{','#library[data-room=stories] #links::before{'):
    assert selector in css,selector
print('Visual pass: hierarchy, archive typography, map/mail integration; no motion overrides')
