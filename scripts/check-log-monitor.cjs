const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync('app/src/main/assets/log-monitor.js','utf8');
let clock=0,seq=0,claimed=false,move=true,refresh=0;
const timers=new Map(),animations=[],routes=[],records=[];
function schedule(fn,delay){timers.set(++seq,{fn,at:clock+delay});return seq;}
async function time(ms){const to=clock+ms;for(;;){const next=[...timers].sort((a,b)=>a[1].at-b[1].at)[0];if(!next||next[1].at>to)break;clock=next[1].at;timers.delete(next[0]);next[1].fn();await Promise.resolve();}clock=to;}
function node(id){return {id,hidden:true,inert:false,dataset:{},textContent:'',classList:new Set(),focus(){this.focused=true;},animate(frames,options){let t;const finished=new Promise(r=>{t=schedule(r,options.duration);});animations.push({id,frames,options});return {finished,cancel(){timers.delete(t);}};}};}
const native={claimLogMonitorBoot(){if(claimed)return false;claimed=true;return true;}};
function setup(){
 const nodes=new Map(),$=id=>{if(!nodes.has(id))nodes.set(id,node(id));return nodes.get(id);};
 $('log-monitor-progress').firstElementChild=$('fill');const body=$('body'),root=$('html'),main=$('main'),r={matches:false,addEventListener(_,fn){this.change=fn;}};
 for(const n of [body,root])n.classList.remove=n.classList.delete;
 const window={ScipOnline:native,__scipLogRefresh(){refresh++;},scrollY:74,scrollTo(_,y){this.scrollY=y;}};
 const c={window,$,canMove:()=>move&&!r.matches,reduced:r,stopPrint(){},cancelTransition(){},show:id=>routes.push(id),record:s=>records.push(s),
 document:{body,documentElement:root,querySelector:()=>main,addEventListener(){}},setTimeout:schedule,clearTimeout:t=>timers.delete(t)};
 vm.createContext(c);vm.runInContext(source,c);return {c,$,main,r,window};
}
(async()=>{
 let {c,$,main,r,window}=setup();const stage=$('log-monitor'),content=$('log-screen-content'),output=$('log-screen-cod'),phase=()=>stage.dataset.phase;
 c.show('logs');assert.equal(phase(),'waiting');assert.equal(output.textContent,'> AWAITING COMMAND...');assert.equal(content.hidden,true);assert.equal(main.inert,true);assert.deepEqual(routes,[]);
 const entry=animations.at(-1);assert.match(entry.frames[0].transform,/rotate\(27deg\)/);assert.match(entry.frames[1].transform,/rotate\(0deg\)/);
 await time(759);assert.equal(phase(),'waiting');await time(1);assert.equal(phase(),'boot');await time(2000);assert.match(output.textContent,/\[ DONE \]/);assert.equal(phase(),'boot');
 await time(210);assert.equal(phase(),'black');assert.ok(content.hidden&&output.hidden);await time(120);assert.equal(phase(),'live');assert.equal(content.inert,false);
 window.scrollY=0;assert.equal(window.__scipLogMonitorBack(),true);assert.equal(phase(),'closing');assert.match(output.textContent,/CLOSING/);assert.equal($('log-monitor-progress').hidden,false);
 await time(760);assert.equal(phase(),'out');assert.equal(animations.at(-1).options.direction,'reverse');assert.deepEqual(animations.at(-1).frames,entry.frames);
 await time(760);assert.ok(stage.hidden&&!main.inert);assert.equal(window.scrollY,74);
 c.show('logs');assert.equal(phase(),'preview');assert.equal(content.hidden,false);assert.equal(output.hidden,true);await time(760);assert.equal(phase(),'live');
 c.show('settings');assert.ok(stage.hidden);assert.deepEqual(routes,['settings']);
 c.show('logs');window.__scipLogMonitorBack();await time(760);assert.equal(phase(),'closing');window.__scipLogMonitorBack();assert.ok(stage.hidden);assert.equal(timers.size,0);
 c.show('logs');r.matches=true;r.change();assert.equal(phase(),'live');window.__scipLogMonitorBack();assert.ok(stage.hidden);
 const recreated=setup();recreated.c.show('logs');assert.equal(recreated.$('log-monitor').dataset.phase,'preview');recreated.c.show('home');
 claimed=false;const cold=setup();cold.c.show('logs');assert.equal(cold.$('log-monitor').dataset.phase,'waiting');cold.c.show('home');
 assert.ok(refresh>=6);console.log('PASS log monitor: cold COD, hard cut, warm rotation, reverse exit, process guard, and reduced motion');
})().catch(e=>{console.error(e);process.exitCode=1;});
