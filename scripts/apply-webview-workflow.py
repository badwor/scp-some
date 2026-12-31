from pathlib import Path
p=Path('.github/workflows/android-signed.yml');s=p.read_text(encoding='utf-8')
anchor='          python3 scripts/apply-author-card.py\n'
# apply-author-card is currently called indirectly; add the shell patch after all source patches.
if anchor not in s:
    needle='          python3 scripts/apply-story-catalog-notes.py\n'
    if needle in s:s=s.replace(needle,needle+'          python3 scripts/apply-embedded-webview.py\n',1)
    else:
        needle='          python3 scripts/apply-room-hierarchy.py\n'
        s=s.replace(needle,needle+'          python3 scripts/apply-embedded-webview.py\n',1)
else:s=s.replace(anchor,anchor+'          python3 scripts/apply-embedded-webview.py\n',1)
p.write_text(s,encoding='utf-8')
