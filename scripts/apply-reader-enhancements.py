from pathlib import Path
import re

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
# Always use the terminal extraction path; the official WebView is never a user-facing destination.
s=s.replace('terminalMode=getPreferences(MODE_PRIVATE).getBoolean("terminal_reader",false);','terminalMode=true;getPreferences(MODE_PRIVATE).edit().putBoolean("terminal_reader",true).apply();')
# Remove original-mode and browser-open controls.
s=re.sub(r'\n\s*boolean styled=article\.getVisibility\(\)==View\.VISIBLE\|\|extracting;\n\s*menu\.add\(styled\?"02  切回原站模式":"02  切换到终端排版".*?\n\s*\}\);', '', s, count=1, flags=re.S)
s=re.sub(r'\n\s*menu\.add\("04  用浏览器打开 ↗",lastUrl!=null,this::browser\);', '', s, count=1)
# Hide the source WebView during loading; only the terminal article can become visible.
s=s.replace('ready=false;failed=false;lastUrl=url;cancelArticle();show(reader);if(terminalMode)curtain.setVisibility(View.VISIBLE);message("");bar.setVisibility(looking?View.GONE:View.VISIBLE);', 'ready=false;failed=false;lastUrl=url;cancelArticle();reader.setVisibility(View.GONE);if(terminalMode)curtain.setVisibility(View.VISIBLE);message("");bar.setVisibility(looking?View.GONE:View.VISIBLE);')
# Extraction must not depend on the hidden source WebView being visible.
s=s.replace('if(!terminalMode||!ready||failed||reader.getVisibility()!=View.VISIBLE||extracting)return;', 'if(!terminalMode||!ready||failed||extracting)return;')
s=s.replace('if(token!=request||!terminalMode||!url.equals(reader.getUrl())||reader.getVisibility()!=View.VISIBLE)return;', 'if(token!=request||!terminalMode||!url.equals(reader.getUrl()))return;')
s=s.replace('if(!url.equals(lastUrl)||!url.equals(w.getUrl())||!official(Uri.parse(url))||reader.getVisibility()!=View.VISIBLE||failed)return;', 'if(!url.equals(lastUrl)||!url.equals(w.getUrl())||!official(Uri.parse(url))||failed)return;')
# Failed extraction closes to the app, never exposing the source page.
s=s.replace('void articleFailure(String text){cancelArticle();stopMotion();show(reader);message(text);}', 'void articleFailure(String text){cancelArticle();stopMotion();closeReader();message(text);}')
# Back from a terminal article goes to its app origin, never to the source page.
s=s.replace('if(article.getVisibility()==View.VISIBLE||extracting){boolean catalogBack=fromCatalog;cancelArticle();if(catalogBack){show(catalog);message("");}else closeReader();return;}', 'if(article.getVisibility()==View.VISIBLE||extracting){boolean catalogBack=fromCatalog;cancelArticle();if(catalogBack){show(catalog);message("");}else closeReader();return;}')
# Ensure the entry point keeps the source WebView hidden while it loads.
s=s.replace('startMotion(url);cancelArticle();show(reader);message("");reader.loadUrl(url);', 'startMotion(url);cancelArticle();show(terminal);reader.setVisibility(View.GONE);message("");reader.loadUrl(url);')
p.write_text(s,encoding='utf-8')
