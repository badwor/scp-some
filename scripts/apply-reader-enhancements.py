from pathlib import Path
p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
# Home and online catalog are the only archive sources; no local demo entries are added here.
p.write_text(s,encoding='utf-8')
