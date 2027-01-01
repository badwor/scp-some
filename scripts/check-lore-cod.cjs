const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync('app/src/main/assets/lore-cod.js','utf8');
function node(text=''){
  return {text,children:[],append(...nodes){this.children.push(...nodes)},replaceChildren(){this.children=[]},setAttribute(){},
    animate(frames,{duration}){
      let timer;const finished=new Promise(resolve=>{timer=schedule(resolve,duration)});
      this.animation={frames,duration,finished,cancel(){timers.delete(timer)}};return this.animation;
    }};
}
let time=0,seq=0,change;
const timers=new Map(),ready=[],closed=[],paper=[];
function schedule(fn,delay){timers.set(++seq,{at:time+delay,fn});return seq;}
async function step(to){
  for(;;){
    const next=[...timers].sort((a,b)=>a[1].at-b[1].at)[0];
    if(!next||next[1].at>to)break;
    time=next[1].at;timers.delete(next[0]);next[1].fn();await Promise.resolve();
  }
  time=to;
}
const main={inert:false},body=node(),head=node(),reduced={matches:false,addEventListener(_,fn){change=fn}};
const window={ScipOnline:{storyPaperDone:t=>ready.push(t),storyExitDone:t=>closed.push(t)},
  __storyPaperStart:(...args)=>paper.push(args),__storyPaperReady:()=>false,__storyPaperClose:()=>false,__storyExitClear:()=>false};
vm.runInNewContext(source,{window,reduced,canMove:()=>!reduced.matches,el:(_,t)=>node(t),stopPrint(){},document:{body,head,querySelector:()=>main},
  performance:{now:()=>time},setTimeout:schedule,clearTimeout:id=>timers.delete(id)});
const stage=body.children[0],box=stage.children[0],log=box.children[1],start=window.__storyPaperStart;
(async()=>{
  assert.equal(start(1,'故事','__LORE_COD__'),true);assert.equal(main.inert,true);assert.equal(stage.hidden,false);
  assert.equal(window.__storyPaperReady(1,'故事'),true);await step(1649);assert.deepEqual(ready,[]);
  await step(1650);assert.deepEqual(ready,[1]);window.__storyPaperClose();assert.equal(stage.hidden,true);assert.equal(main.inert,false);
  assert.equal(window.__loreCodExit(99),false);assert.equal(window.__loreCodExit(1),true);
  await step(2320);assert.match(log.children.at(-1).text,/返回上一级/);
  await step(3299);assert.equal(stage.hidden,false);assert.deepEqual(closed,[]);
  await step(3300);assert.match(box.animation.frames.at(-1).transform,/100%/);
  await step(3620);assert.deepEqual(closed,[1]);assert.equal(main.inert,false);assert.equal(stage.hidden,true);
  start(2,'背景设定','__LORE_COD__');await step(5800);window.__storyPaperReady(2,'背景设定');
  await step(6699);assert.deepEqual(ready,[1]);await step(6700);assert.deepEqual(ready,[1,2]);
  window.__storyPaperClose();assert.equal(window.__loreCodExit(2),true);
  reduced.matches=true;change();assert.deepEqual(closed,[1,2]);assert.equal(stage.hidden,true);assert.equal(main.inert,false);
  assert.equal(start(3,'不播动效','__LORE_COD__'),false);
  reduced.matches=false;start(4,'取消加载','__LORE_COD__');window.__storyPaperClose();await step(10000);
  assert.deepEqual(ready,[1,2]);assert.equal(window.__loreCodExit(4),false);
  start(5,'目录故事','原简介');assert.deepEqual(paper,[[5,'目录故事','原简介']]);
  assert.equal(timers.size,0);console.log('PASS COD: fast/slow load, extended entry/exit holds, cancel, reduced motion, and paper fallback');
})().catch(error=>{console.error(error);process.exitCode=1});
