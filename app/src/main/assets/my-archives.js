;(()=>{
 const page=$('my-archives'),list=$('archive-items'),status=$('archive-status');
 const tabs=[...page.querySelectorAll('[data-archive-kind]')];
 const valid=/^https:\/\/scp-wiki-cn\.wikidot\.com\/[a-z0-9][a-z0-9_:-]{0,191}\/?$/;
 let kind='recent',shelf={};
 function render(){
   const entries=Array.isArray(shelf[kind])?shelf[kind]:[],nodes=document.createDocumentFragment();
   tabs.forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.archiveKind===kind)));
   entries.forEach(item=>{
     if(!item||!valid.test(item.url))return;
     const slug=new URL(item.url).pathname.slice(1).replace(/\/$/,''),title=item.title&&item.title!==item.url?item.title:slug;
     const row=el('button','');row.type='button';row.append(el('strong',title),el('small',slug+' · '+(item.progress>0?'读到 '+Math.max(1,Math.round(item.progress/100))+'%':'从头阅读')));
     row.onclick=()=>{if(window.ScipOnline?.openArchive)window.ScipOnline.openArchive(item.url);};nodes.append(row);
   });
   const y=window.scrollY;
   list.replaceChildren(nodes);
   if(window.scrollY!==y)window.scrollTo(0,y);
   status.textContent=list.childElementCount?list.childElementCount+' 条 · 打开过的正文会自动缓存':({recent:'还没有阅读记录。',favorite:'可在正文菜单中收藏档案。',bookmark:'可在正文菜单中添加书签。'})[kind];
 }
 tabs.forEach(button=>button.onclick=()=>{kind=button.dataset.archiveKind;render();});
 window.__scipArchiveShelf=data=>{
   try{shelf=JSON.parse(data)||{};}catch(_){shelf={};}
   if(!page.hidden)render();
 };
 window.__scipArchiveReturn=()=>{if(!page.hidden)window.ScipOnline?.readArchiveShelf?.();};
 const before=show;
 show=function(id,...args){
   const entering=id==='my-archives'&&page.hidden;
   const out=before.call(this,id,...args);
   if(id==='my-archives'&&!page.hidden){
     render();window.ScipOnline?.readArchiveShelf?.();
     if(entering)transition(id,args[0]??0);
   }
   return out;
 };
})();
