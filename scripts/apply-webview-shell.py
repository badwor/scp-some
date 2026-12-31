from pathlib import Path
import runpy

# The ordinary synchronization patch is the source of truth; this adds the WebView shell restrictions afterward.
for name in ('apply-theme-sync.py','apply-reader-enhancements.py','apply-native-reader.py','apply-embedded-webview.py'):
    runpy.run_path(str(Path(__file__).with_name(name)),run_name='__main__')
