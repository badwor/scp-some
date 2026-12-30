from pathlib import Path

p = Path('app/src/main/assets/alarm-warning.js')
s = p.read_text(encoding='utf-8')
if 'function coneMask(' not in s:
    start = s.index('  function lightMask(')
    end = s.index('  function setLiveLights(', start)
    s = s[:start] + '''  const steady = [1, 1];
  const ease = (t,a,b) => {const p=Math.max(0,Math.min(1,(t-a)/(b-a)));return p*p*(3-2*p);};
  const rising = t => [ease(t,0,1250),ease(t,280,1530)];
  let liveFrame=0,liveStart=0;
  function coneMask(canvas,ctx,w,h,dark,levels){
    if(!ctx||!w||!h)return;
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
    ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;
    ctx.clearRect(0,0,w,h);ctx.fillStyle=`rgba(0,0,0,${dark})`;ctx.fillRect(0,0,w,h);
    const length=w*.75, half=Math.min(h*.135,w*.24);
    for(const mode of ['destination-out','source-over']){
      ctx.globalCompositeOperation=mode;
      for(const [i,side] of sides.entries()){
        if(levels[i]<=0)continue;
        const left=side==='left';
        for(const row of lampRows){
          ctx.save();ctx.translate(w*(left?-.16:1.16),h*(row+(left?-.055:.055)));ctx.scale(left?1:-1,1);
          const cut=mode==='destination-out';
          const g=ctx.createLinearGradient(0,0,length,0);
          g.addColorStop(0,cut?'rgba(0,0,0,1)':'rgba(255,123,105,.19)');
          g.addColorStop(.58,cut?'rgba(0,0,0,.94)':'rgba(255,98,82,.13)');
          g.addColorStop(1,cut?'rgba(0,0,0,0)':'rgba(255,75,60,0)');
          ctx.fillStyle=g;
          // Nested widths soften the cone edges without painting over the central shadows.
          for(let k=0;k<9;k++){
            const edge=half*(1-k*.058);ctx.globalAlpha=levels[i]*(cut?.30:.14);
            ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(length,-edge);ctx.lineTo(length,edge);ctx.closePath();ctx.fill();
          }
          ctx.restore();
        }
      }
    }
    ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';
  }
  function repaint(now=performance.now()){
    if(!liveLayer)return;
    const elapsed=now-liveStart;
    const moving=liveStart>0&&elapsed<1530&&!reduced.matches&&document.body.classList.contains('motion');
    coneMask(liveCanvas,liveContext,liveLayer.clientWidth,liveLayer.clientHeight,.60,moving?rising(elapsed):steady);
    return moving;
  }
  function tickLive(now){liveFrame=repaint(now)?requestAnimationFrame(tickLive):0;}
  function resizeLive(){repaint();}
''' + s[end:]
    s=s.replace('function setLiveLights(on){','function setLiveLights(on,gradual=false){',1)
    s=s.replace("window.removeEventListener('resize',repaint);", "window.removeEventListener('resize',resizeLive);cancelAnimationFrame(liveFrame);liveFrame=0;")
    s=s.replace("window.addEventListener('resize',repaint);repaint();", "window.addEventListener('resize',resizeLive);liveStart=gradual?performance.now():0;tickLive(performance.now());")
    s=s.replace('setLiveLights(!!on);','setLiveLights(!!on,!running);')
    s=s.replace('ended=false,lightsOn=false','ended=false')
    s=s.replace('main.inert=wasInert;running=false;done();','main.inert=wasInert;setLiveLights(true);running=false;done();')
    s=s.replace('      if(t>=1320&&!lightsOn){lightsOn=true;setLiveLights(true);}\n','')
    old = '      lightMask(shade,ctx,layer.clientWidth,layer.clientHeight,(lightsOn?.20:.64)*ease(t,0,510),lightsOn?1:0);\n      core.style.opacity=String(clarity);core.style.filter=`blur(${16*(1-clarity)}px)`;layer.style.opacity=String(fade);frame=requestAnimationFrame(paint);'
    new = '      coneMask(shade,ctx,layer.clientWidth,layer.clientHeight,.60*ease(t,0,510),rising(t-1240));\n      core.style.opacity=String(clarity*fade);core.style.filter=`blur(${16*(1-clarity)}px)`;skip.style.opacity=String(fade);frame=requestAnimationFrame(paint);'
    assert s.count(old)==1
    s=s.replace(old,new)
    p.write_text(s,encoding='utf-8')

g=Path('app/build.gradle')
s=g.read_text(encoding='utf-8').replace('versionCode 138','versionCode 139').replace("versionName '0.9.48'","versionName '0.9.49'")
assert 'versionCode 139' in s and "versionName '0.9.49'" in s
g.write_text(s,encoding='utf-8')
