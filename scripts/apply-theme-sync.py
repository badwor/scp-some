from pathlib import Path

p = Path('app/src/main/assets/alarm-warning.js')
s = p.read_text(encoding='utf-8')
def edit(old, new):
    global s
    if new in s:
        return
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

edit('    const length=w*.75, half=Math.min(h*.135,w*.24);', '''    const length=w*.84, half=Math.min(h*.17,w*.30);
    // Inward axes stay nearly horizontal; each row has its own small tilt.
    const tilts=[[-5,2,5.5],[4,-2.5,-6]];''')
edit("        for(const row of lampRows){\n          ctx.save();ctx.translate(w*(left?-.16:1.16),h*(row+(left?-.055:.055)));ctx.scale(left?1:-1,1);", '''        for(const [j,row] of lampRows.entries()){
          ctx.save();ctx.translate(w*(left?-.16:1.16),h*(row+(left?-.055:.055)));ctx.scale(left?1:-1,1);
          ctx.rotate(tilts[i][j]*Math.PI/180);''')
edit("          g.addColorStop(.58,cut?'rgba(0,0,0,.94)':'rgba(255,98,82,.13)');", "          g.addColorStop(.48,cut?'rgba(0,0,0,.88)':'rgba(255,98,82,.12)');\n          g.addColorStop(.83,cut?'rgba(0,0,0,.27)':'rgba(255,87,70,.035)');")
edit('''          // Nested widths soften the cone edges without painting over the central shadows.
          for(let k=0;k<9;k++){
            const edge=half*(1-k*.058);ctx.globalAlpha=levels[i]*(cut?.30:.14);''', '''          // Give the widest layers the least weight for a soft, feathered edge.
          const steps=16;
          for(let k=0;k<steps;k++){
            const f=(k+.5)/steps, edge=half*(1-f*.72);
            const weight=(6*f*(1-f))/steps;
            ctx.globalAlpha=levels[i]*(cut?1-Math.pow(.04,weight):1.25*weight);''')
p.write_text(s,encoding='utf-8')

g=Path('app/build.gradle')
s=g.read_text(encoding='utf-8').replace('versionCode 139','versionCode 140').replace("versionName '0.9.49'","versionName '0.9.50'")
assert 'versionCode 140' in s and "versionName '0.9.50'" in s
g.write_text(s,encoding='utf-8')
