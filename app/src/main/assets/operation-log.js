;(()=>{
 const page=$('logs'),view=$('history'),status=$('log-export-status');
 const online=()=>window.ScipOnline;
 const keys=['theme','motion','showFeatured','showTagline','showMap','showRandom','showRecent','showMail','showState'];
 const settingValue=(k,v)=>k==='theme'?(['green','blue','gold','gray'].includes(v)?v:'unknown'):String(v===true);
 window.__scipLogText=text=>{if(!page.hidden)view.textContent=text;};
 window.__scipLogExportResult=message=>{status.textContent=message;};
 window.__scipLogSettings=(key,value,saved)=>{
   if(keys.includes(key))record('settings.changed | key='+key+' value='+settingValue(key,value)+' saved='+saved);
 };
 const snapshot=()=>record('settings.snapshot | '+keys.map(k=>k+'='+settingValue(k,prefs[k])).join(' ')+' reduced_motion='+reduced.matches);
 const originalShow=show;
 show=function(id,...args){
   const result=originalShow.call(this,id,...args);
   if(id==='logs')online()?.readOperationLog?.();
   return result;
 };
 $('export-operation-log').onclick=()=>{
   if(online()?.exportOperationLog){status.textContent='Choose where to save the log file.';online().exportOperationLog();}
   else status.textContent='Log export is available in the Android app only.';
 };
 window.__scipLogRefresh=()=>{if(!page.hidden)online()?.readOperationLog?.();};
 const buttons={menu:'navigation.open_drawer',close:'navigation.close_drawer',shuffle:'home.shuffle_excerpt',
   'check-release':'updates.manual_check', 'open-release':'updates.open_release_page',
   'open-reader-settings':'reader.open_settings',turn:'profile.flip_card',upload:'profile.choose_image',
   'saveProfile':'profile.submit',skip:'animation.skip'};
 document.addEventListener('click',e=>{
   const b=e.target.closest?.('button,a');if(!b)return;
   if(Object.prototype.hasOwnProperty.call(buttons,b.id))record(buttons[b.id]);
   else if(b.matches('#mailList > button'))record('inbox.open_message');
   else if(b.matches('#archive-items > button'))record('archive_shelf.open_item');
   else if(b.matches('.back'))record('navigation.back');
 },true);
 window.addEventListener('error',event=>{
   if(!event.error)return;
   const name=event.error.name;
   record('terminal.script_error | type='+(/^[A-Za-z]{1,32}$/.test(name)?name:'Error')+' line='+(Number(event.lineno)||0),'WARN');
 });
 window.addEventListener('unhandledrejection',()=>record('terminal.unhandled_promise_rejection','WARN'));
 snapshot();
})();
