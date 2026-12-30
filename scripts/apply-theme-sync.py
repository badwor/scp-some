from pathlib import Path
import subprocess

p = Path('app/src/main/assets/anomaly-events.js')
s = p.read_text(encoding='utf-8')
def replace(old, new):
    global s
    if new in s:
        return
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

replace('document.createTreeWalker(home,NodeFilter.SHOW_TEXT)', 'document.createTreeWalker(main,NodeFilter.SHOW_TEXT)')
replace('#anomaly-lab,script,style,select,button,svg,[hidden]', 'script,style,select,svg,dialog,[hidden]')
replace('r.bottom>0&&r.top<innerHeight)out.push', 'r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth)out.push')
replace("if(scramble){set(row,chars.map((c,j)=>/\\s/.test(c)||(j+i)%3===0?c:('▓▒░#∷?'[(j+i)%6])).join(''));}", "if(scramble){set(row,chars.map((c,j)=>/\\s/.test(c)?c:('▓▒░#∷?'[(j+i)%6])).join(''));}")
replace('[[460,.34],[690,.67],[895,.86]]', '[[560,.26],[850,.52],[1110,.77]]')
replace('      after(()=>{glitch();restore();shifted.forEach(a=>a.cancel());},1080);\n      done(1210);', '      const recover=scramble?1370:1080;\n      after(()=>{glitch();restore();shifted.forEach(a=>a.cancel());},recover);\n      done(recover+140);')
replace("        case 'offset':distort(false);break;", "        case 'offset':distort(false);break;\n        case 'scramble':distort(true);break;")
replace('          }done(1050);break;\n        }\n      }', '          }done(1050);break;\n        }\n        default:finish(false);break;\n      }')
p.write_text(s, encoding='utf-8')
subprocess.run(['node', '--check', str(p)], check=True)
subprocess.run(['python3', 'scripts/check-anomaly-browser.py'], check=True)

g = Path('app/build.gradle')
s = g.read_text(encoding='utf-8').replace('versionCode 147\n','versionCode 148\n').replace("versionName '0.9.57'","versionName '0.9.58'")
assert 'versionCode 148\n' in s and "versionName '0.9.58'" in s and "+anomalyEvents.getText('UTF-8')+" in s
g.write_text(s, encoding='utf-8')
