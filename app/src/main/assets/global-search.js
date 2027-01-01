;(() => {
  const slugOK=/^[a-z0-9][a-z0-9_-]{0,99}$/;
  const normalize=s=>String(s).normalize('NFKC').toLowerCase().replace(/[‐‑‒–—−]/g,'-').trim();
  const compact=s=>s.replace(/[\s_-]/g,'');
  const kinds={project:'项目档案',story:'基金会故事',lore:'背景设定',rank:'评分最高'};
  function merge(projects,rooms,lore){
    const bySlug=new Map();
    function add(slug,title,kind,category,desc=''){
      if(typeof slug!=='string'||!slugOK.test(slug)||typeof title!=='string'||!title.trim())return;
      if(bySlug.has(slug))return;
      title=title.trim().slice(0,240);
      bySlug.set(slug,{slug,title,kind,category,desc:typeof desc==='string'?desc.slice(0,240):'',
        hay:normalize(`${slug} ${title} ${kinds[kind]} ${category}`),code:compact(normalize(slug)),name:normalize(title)});
    }
    // Lore and identified tales have dedicated reader routes; rankings may duplicate them.
    for(const r of lore)if(Array.isArray(r))add(r[0],r[1],'lore','SCP 背景设定');
    for(const r of projects)if(Array.isArray(r))add(r[0],r[1],'project',r[2]);
    for(const [id,label] of [['cn-original','中文原创'],['translated','已译故事'],['featured','精品故事'],['top-tale','故事排行']]){
      for(const r of Array.isArray(rooms[id])?rooms[id]:[])if(Array.isArray(r))add(r[0],r[1],'story',label,r[3]);
    }
    for(const [id,label] of [['top-all','总榜'],['top-scp','项目排行'],['top-goi','GOI'],['top-month','本月排行']]){
      for(const r of Array.isArray(rooms[id])?rooms[id]:[])if(Array.isArray(r))add(r[0],r[1],id==='top-scp'?'project':'rank',label);
    }
    return [...bySlug.values()];
  }
  function find(index,query,scope){
    const q=normalize(query), key=compact(q), parts=q.split(/\s+/).filter(Boolean);
    if(!parts.length)return [];
    const code=/^(?:scp)?(cn)?(\d{1,5})(j|ex)?$/.exec(key);
    const canonical=code?'scp'+(code[1]||'')+String(Number(code[2])).padStart(3,'0')+(code[3]||''):'';
    const hits=[];
    for(const row of index){
      if(scope!=='all'&&scope!==row.kind)continue;
      const score=(code&&row.code===canonical)||row.code===key?0:row.name===q?1:row.name.startsWith(q)?2:
        row.name.includes(q)?3:parts.every(p=>row.hay.includes(p))?4:-1;
      if(score>=0)hits.push([score,row]);
    }
    return hits.sort((a,b)=>a[0]-b[0]||a[1].slug.localeCompare(b[1].slug)).map(pair=>pair[1]);
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={merge,find};return;}

  const page=$('global-search'), query=$('global-search-query'), form=$('global-search-form');
  if(!page||!query||!form)return;
  const filters=[...$('global-search-filters').querySelectorAll('button')];
  const results=$('global-search-results'), status=$('global-search-status'), more=$('global-search-more');
  let scope='all', projectRows=[], index=null, loading=null, failed=false, timer, hits=[], offset=0;
  const readRooms=()=>{try{return JSON.parse($('room-catalog-data').textContent)||{};}catch(_){return {};}};
  function rebuild(){
    const lore=[...document.querySelectorAll('#lore-links [data-lore-slug]')].map(b=>[b.dataset.loreSlug,b.querySelector('.lore-title')?.textContent]);
    index=merge(projectRows,readRooms(),lore);
  }
  function prepare(){
    if(!index)rebuild();
    if(loading)return;
    failed=false;
    loading=fetch('/global-project-index.json').then(r=>{
      if(!r.ok)throw Error('index unavailable');return r.json();
    }).then(rows=>{
      if(!Array.isArray(rows)||!rows.length)throw Error('empty index');
      projectRows=rows;rebuild();
    }).catch(()=>{failed=true;loading=null;}).finally(()=>{if(!page.hidden)render();});
  }
  function open(row){
    query.blur();
    const bridge=window.ScipOnline;
    if(row.kind==='story'&&bridge?.openStory)return bridge.openStory(row.slug,row.title,row.desc);
    if(row.kind==='lore'&&bridge?.openLore)return bridge.openLore(row.slug,row.title);
    location.assign('https://scp-wiki-cn.wikidot.com/'+row.slug);
  }
  function append(){
    const fragment=document.createDocumentFragment();
    for(const row of hits.slice(offset,offset+40)){
      const button=el('button','');button.type='button';
      button.append(el('strong',row.title),el('small',row.slug+' · '+kinds[row.kind]+' / '+row.category));
      button.addEventListener('click',()=>open(row));fragment.append(button);
    }
    offset=Math.min(hits.length,offset+40);results.append(fragment);more.hidden=offset>=hits.length;
  }
  function render(){
    clearTimeout(timer);offset=0;results.replaceChildren();
    const q=query.value.trim();hits=q?find(index||[],q,scope):[];
    const note=failed?'项目索引不可用，仍可搜索其他目录。':projectRows.length?'':'正在读取项目索引…';
    status.textContent=(q?(hits.length?`${hits.length} 条结果`:'未找到匹配条目'):'搜索目录索引，不搜索正文。')+(note?' · '+note:'');
    append();
  }
  query.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(render,90);});
  form.addEventListener('submit',e=>{e.preventDefault();query.blur();render();});
  more.addEventListener('click',append);
  for(const button of filters)button.addEventListener('click',()=>{
    scope=button.dataset.scope;
    for(const b of filters)b.setAttribute('aria-pressed',String(b===button));
    render();
  });
  const previous=show;
  show=function(id,y=0){
    const entering=id==='global-search'&&page.hidden;
    const out=previous.call(this,id,y);
    if(entering&&!page.hidden){transition(id,y);prepare();render();}
    return out;
  };
})();
