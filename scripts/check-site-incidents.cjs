const assert=require('node:assert/strict'), vm=require('node:vm'),fs=require('node:fs');
const {model,cases}=require('../app/src/main/assets/site-incidents.js');
const {areas,phases,status}=require('../app/src/main/assets/site-map.js');
assert.equal(areas.length,4);
assert.ok(areas.reduce((n,area)=>n+area.rooms.length,0)>=32);
for(const [,layer,room] of Object.values(cases))assert.ok(areas.find(a=>a.id===layer).rooms.some(r=>r[0]===room));
const state=model(), e=state.add('red',1234),copy=state.add('red',1234);
assert.notEqual(e.id,copy.id);
assert.equal(state.add('invalid',1234),null);
assert.equal(state.advance(e,'archive'),false);
assert.ok(state.advance(e,'compare'));assert.ok(state.advance(e,'archive'));assert.equal(e.step,2);
assert.equal(model(JSON.parse(JSON.stringify(state.entries()))).entries().find(x=>x.id===e.id).decision,'archive');
const [surface,office,light,heavy]=areas;
assert.notDeepEqual(status(surface,0,[]),status(surface,28,[]));
assert.notDeepEqual(status(heavy,0,[]),status(heavy,28,[]));
assert.equal(status(office,0,[{region:'office',room:'o5',state:'alert'}],phases[0]).o5,'alert');
assert.equal(status(light,0,[{region:'light',room:'l5',state:'watch'}],phases[0]).l5,'alert');
assert.equal(status(light,0,[],phases[2]).l5,'watch');
for(const phase of phases)for(const room of Object.keys(phase.zones))assert.ok(areas.some(area=>area.rooms.some(r=>r[0]===room)));
function node(textContent=''){return {textContent,children:[],hidden:false,append(...x){this.children.push(...x);},prepend(x){this.children.unshift(...x.children);},replaceChildren(){this.children=[];}};}
const nodes={}, $=id=>nodes[id]??=node(), logs=[];
let saved,refresh=0,pages=[];
const ctx={$ ,window:{scrollY:120,__scipRefreshSiteMap(){refresh++;}},document:{createDocumentFragment:()=>node()},
  load(){return [];},save(_,data){saved=JSON.parse(JSON.stringify(data));},record:q=>logs.push(q),el:(_,text)=>node(text),
  unreadMails:()=>2,renderMails(){ $('mailList').replaceChildren();},show:id=>pages.push(id),savedY:0};
vm.runInNewContext(fs.readFileSync('app/src/main/assets/site-incidents.js','utf8'),ctx);
ctx.window.__scipIncident('shake');ctx.window.__scipIncident('black');
assert.equal(ctx.unreadMails(),4);assert.equal($('mailList').children.length,2);
$('mailList').children[0].onclick();assert.equal(ctx.unreadMails(),3);assert.deepEqual(pages,['mail']);assert.equal(ctx.savedY,120);
const box=$('incident-actions');box.children.at(-1).onclick();assert.match(box.children[2].textContent,/对照记录/);
box.children.at(-1).onclick();assert.match(box.children.at(-1).textContent,/已归档/);assert.equal(saved[0].step,2);
assert.equal(ctx.window.__scipSiteIncidents().length,1);assert.equal(refresh,4);assert.equal(logs.length,4);
ctx.show('mail');assert.ok(box.hidden);
console.log('PASS station: four maps, telemetry, drill priority, unique incident messages and in-mail disposition');
