const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const assets='app/src/main/assets/';
const src=fs.readFileSync(assets+'alarm-warning.js','utf8')+'\n'+fs.readFileSync(assets+'anomaly-events.js','utf8');
function make(surface){
  let paints=0, n=0;const timers=new Map(), animations=[];
  const ctx=new Proxy({createLinearGradient(){return {addColorStop(){}}},fill(){paints++}}, {get(t,k){return k in t?t[k]:()=>{};}});
  function node(tag){return {tag,style:{},hidden:false,children:[],clientWidth:440,clientHeight:880,
    classList:{items:new Set(),contains(x){return this.items.has(x)},add(x){this.items.add(x)},remove(x){this.items.delete(x)}},
    append(...xs){for(const x of xs){x.parent=this;this.children.push(x)}},remove(){if(this.parent)this.parent.children=this.parent.children.filter(x=>x!==this)},
    setAttribute(){},querySelector(){return node('stub')},getContext:()=>ctx,
    animate(frames,opt){const anim={target:this,frames,opt,cancel(){this.cancelled=true}};animations.push(anim);return anim;}};}
  const body=node('body'),main=node('main'),head=node('head'),root=node('html'),monitor=surface==='logs'?node('monitor'):null;
  const document={body,head,documentElement:root,hidden:false,
    querySelector:s=>s==='main'?main:null,getElementById:s=>s==='log-screen'?monitor:s==='log-monitor'&&monitor?{hidden:false}:null,createElement:node,addEventListener(){}};
  const window={__scipNativeEffects:true,addEventListener(){},removeEventListener(){}};
  const m=Object.create(Math);m.random=()=>.11; // Shake: verify the animation targets the visible surface.
  const c={window,document,Math:m,matchMedia:()=>({matches:false}),MutationObserver:class{observe(){}},performance:{now:()=>1},
    requestAnimationFrame:()=>1,cancelAnimationFrame(){},setTimeout(f,d){timers.set(++n,{f,d});return n},clearTimeout:i=>timers.delete(i),setInterval:()=>0,clearInterval(){}};
  vm.runInNewContext(src,c);
  return {api:window.__scipAnomalyTest,lights:window.__scipLiveLights,body,animations,timers,main,monitor,paints:()=>paints};
}
for(const surface of ['article','catalog','logs']){
  const x=make(surface);
  assert.equal(x.timers.size,0,'managed document has no independent timer');
  x.lights(true);const rendered=x.paints();assert.ok(rendered>0);assert.equal(x.body.children.filter(x=>x.className==='alarm-live-lights').length,1);
  x.lights(true);assert.equal(x.paints(),rendered);x.lights(false);assert.equal(x.body.children.length,0);
  assert.equal(x.api.playRandom(),'');x.api.host(true,true,true);assert.equal(x.api.playRandom(),'');
  x.api.host(true,true,false);assert.equal(x.api.playRandom(),'shake');assert.equal(x.animations.at(-1).target,x.monitor||x.main);
  x.api.host(false,true,false);assert.equal(x.timers.size,0);assert.ok(x.animations.at(-1).cancelled);assert.equal(x.body.children.length,0);
  x.api.host(true,false,false);assert.equal(x.api.playRandom(),'shake');assert.equal(x.body.children[0].className,'anomaly-toast');
}
console.log('PASS global effects: article/catalog/logs, shared lamp renderer, visible-only anomalies, alert and motion guards');
