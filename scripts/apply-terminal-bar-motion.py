from pathlib import Path
import subprocess

source=Path('app/src/main/assets/terminal-bar.js').read_text(encoding='utf-8')
assert "duration:320,easing:'cubic-bezier(.20,.78,.20,1)'" in source
assert "bar.classList.toggle('terminal-bar-away',away)" in source
assert "matchMedia('(prefers-reduced-motion: reduce)')" in source
subprocess.run(['node','scripts/check-terminal-bar.cjs'],check=True)
print('Terminal bar: direction-aware sliding, full-width centered frame and reduced-motion fallback')
