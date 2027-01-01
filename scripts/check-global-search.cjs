const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const path='../app/src/main/assets/global-search.js';
const {merge,find}=require(path);
const projects=[['scp-173','SCP-173 · 雕像','原站项目'],['scp-cn-002','中文分部档案','中文分部'],['scp-042-j','笑话','搞笑 SCP'],['https://elsewhere.test','站外','原站项目']];
const rooms={'cn-original':[['story-one','夜班故事',null,'简介']], 'top-all':[['story-one','重复',100],['scp-173','重复',90],['rank-only','榜单档案',80]]};
const lore=[['about-the-scp-foundation','关于基金会']];
const index=merge(projects,rooms,lore),slugs=(q,scope='all')=>find(index,q,scope).map(x=>x.slug);
assert.equal(index.length,6);
assert.equal(slugs('ＳＣＰ－１７３')[0],'scp-173');
assert.equal(slugs('cn 2')[0],'scp-cn-002');
assert.equal(slugs('42-j')[0],'scp-042-j');
assert.deepEqual(slugs('雕像'),['scp-173']);
assert.deepEqual(slugs('搞笑'),['scp-042-j']);
assert.deepEqual(slugs('夜班','project'),[]);
assert.deepEqual(slugs('夜班','story'),['story-one']);
assert.deepEqual(slugs('背景设定','lore'),['about-the-scp-foundation']);
assert.deepEqual(slugs('榜单'),['rank-only']);
assert.deepEqual(slugs('   '),[]);

function node(text=''){
  return {textContent:text,value:'',children:[],handlers:{},hidden:false,append(...nodes){this.children.push(...nodes.flatMap(n=>n.fragment?n.children:[n]));},
    replaceChildren(){this.children=[];},addEventListener(name,fn){this.handlers[name]=fn;},setAttribute(){},blur(){},querySelectorAll(){return [];}};
}
const nodes={}, $=id=>nodes[id]??=node();
$('global-search').hidden=true;$('room-catalog-data').textContent=JSON.stringify(rooms);
const calls=[], results=$('global-search-results');
const ctx={$,document:{querySelectorAll:()=>[{dataset:{loreSlug:lore[0][0]},querySelector:()=>node(lore[0][1])}],createDocumentFragment:()=>Object.assign(node(),{fragment:true})},el:(_,t)=>node(t),
  show(id){$('global-search').hidden=id!=='global-search';},transition:(...args)=>calls.push(args),
  fetch:async url=>{assert.equal(url,'/global-project-index.json');return {ok:true,json:async()=>projects};},
  window:{ScipOnline:{openStory:(...args)=>calls.push(args),openLore:(...args)=>calls.push(args)}},
  location:{assign:url=>calls.push(url)},setTimeout,clearTimeout};
(async()=>{
  vm.runInNewContext(fs.readFileSync('app/src/main/assets/global-search.js','utf8'),ctx);
  ctx.show('global-search');assert.deepEqual(calls.shift(),['global-search',0]);
  await new Promise(resolve=>setImmediate(resolve));
  const input=$('global-search-query'),submit=$('global-search-form').handlers.submit;
  for(const [text,expected] of [['173','https://scp-wiki-cn.wikidot.com/scp-173'],['夜班',['story-one','夜班故事','简介']],['关于基金会',['about-the-scp-foundation','关于基金会']]]){
    input.value=text;submit({preventDefault(){}});assert.equal(results.children.length,1);results.children[0].handlers.click();assert.deepEqual(calls.shift(),expected);
  }
  ctx.show('global-search');assert.deepEqual(calls,[]);
  console.log('PASS global search: index merge, normalized IDs, categories, sidebar transition and reader routes');
})().catch(e=>{console.error(e);process.exitCode=1;});
