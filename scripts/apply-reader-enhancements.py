from pathlib import Path

p=Path('app/src/main/java/cn/badwor/scip/MainActivity.java')
s=p.read_text(encoding='utf-8')
# Always use the terminal extraction path; the official WebView is never a user-facing destination.
s=s.replace('terminalMode=getPreferences(MODE_PRIVATE).getBoolean("terminal_reader",false);','terminalMode=true;getPreferences(MODE_PRIVATE).edit().putBoolean("terminal_reader",true).apply();')
# Do not expose original-mode or browser-open controls in the reader popup.
import re
s=re.sub(r'\n\s*boolean styled=article\.getVisibility\(\)==View\.VISIBLE\|\|extracting;\n\s*menu\.add\(styled\?"02  切回原站模式":"02  切换到终端排版".*?\n\s*\}\);', '', s, count=1, flags=re.S)
s=re.sub(r'\n\s*menu\.add\("04  用浏览器打开 ↗",lastUrl!=null,this::browser\);', '', s, count=1)
# Failed extraction closes instead of exposing the official source page.
s=s.replace('void articleFailure(String text){cancelArticle();stopMotion();show(reader);message(text);}', 'void articleFailure(String text){cancelArticle();stopMotion();closeReader();message(text);}')
# Back from terminal article returns to its originating app page, never to the official WebView.
s=s.replace('if(article.getVisibility()==View.VISIBLE||extracting){cancelArticle();show(reader);message("");return;}', 'if(article.getVisibility()==View.VISIBLE||extracting){boolean catalogBack=fromCatalog;cancelArticle();if(catalogBack){show(catalog);message("");}else closeReader();return;}')
# Keep the official page covered while extraction runs.
s=s.replace('ready=false;failed=false;lastUrl=url;cancelArticle();show(reader);message("");bar.setVisibility(looking?View.GONE:View.VISIBLE);', 'ready=false;failed=false;lastUrl=url;cancelArticle();show(reader);if(terminalMode)curtain.setVisibility(View.VISIBLE);message("");bar.setVisibility(looking?View.GONE:View.VISIBLE);')
p.write_text(s,encoding='utf-8')
