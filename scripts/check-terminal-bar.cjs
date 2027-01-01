const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync('app/src/main/assets/terminal-bar.js','utf8');
const handlers={},frames=new Map();let seq=0,current=null,reduced=false,raf=null;
const classes=new Set();
const bar={classList:{contains:x=>classes.has(x),toggle(x,on){on?classes.add(x):classes.delete(x);}},animate(kf,options){
 const a={kf,options,cancel(){this.cancelled=true;frames.delete(this);},onfinish:null};frames.set(a,true);current=a;return a;
}};
const menu={hidden:false},desk={children:[{}]};
const window={scrollY:0,addEventListener(k,fn){handlers[k]=fn;}};
const document={getElementById:id=>({'terminal-bar':bar,menu,desk})[id]};
const context={window,document,MutationObserver:class{constructor(fn){this.fn=fn;}observe(){}},
 matchMedia:()=>({matches:reduced}),getComputedStyle:()=>({transform:classes.has('terminal-bar-away')?'matrix(1,0,0,1,0,-64)':'matrix(1,0,0,1,0,0)'}),
 requestAnimationFrame:fn=>{raf=fn;return ++seq;},cancelAnimationFrame(){raf=null}};
vm.runInNewContext(source,context);
function scroll(y){window.scrollY=y;handlers.scroll();const fn=raf;raf=null;if(fn)fn();}
scroll(40);assert.equal(classes.has('terminal-bar-away'),true);assert.equal(current.options.duration,320);
scroll(20);assert.equal(classes.has('terminal-bar-away'),false);assert.equal(current.kf[0].transform,'matrix(1,0,0,1,0,-64)');
current.onfinish();assert.equal(current.cancelled,true);
reduced=true;scroll(50);assert.equal(classes.has('terminal-bar-away'),true);assert.equal(current.cancelled,true);
console.log('PASS terminal bar: scroll-direction animations, interruption, reduced-motion fallback');
