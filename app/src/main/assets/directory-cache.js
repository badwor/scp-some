/* Shared by the local projects and story / ranking indexes. */
var ScipDirectoryCache = (function () {
  'use strict';
  var day=86400000, session=Object.create(null);
  function timestamp(time){return typeof time==='number'&&isFinite(time)&&time>0&&time<=Date.now()+300000;}
  function expired(time){return !timestamp(time)||Date.now()-time>=7*day;}
  function describe(label,time){
    if(!timestamp(time))return label+' · 更新时间未知 · 可能过期';
    return label+' · 更新于 '+new Date(time).toLocaleString()+(expired(time)?' · 可能过期':'');
  }
  function read(key,valid){
    var saved=session[key];
    if(!saved){try{saved=JSON.parse(localStorage.getItem(key));}catch(e){return null;}}
    return saved&&timestamp(saved.time)&&valid(saved.data)?saved:null;
  }
  function save(key,time,data){
    var entry={time:time,data:data};session[key]=entry;
    try{localStorage.setItem(key,JSON.stringify(entry));return true;}catch(e){return false;}
  }
  function fetchIndex(path){
    var control=typeof AbortController==='function'?new AbortController():null;
    return new Promise(function(resolve,reject){
      var timer=setTimeout(function(){reject(Error('timeout'));if(control)control.abort();},15000);
      var options={cache:'no-store'};if(control)options.signal=control.signal;
      fetch(path,options).then(function(r){if(!r.ok)throw Error('HTTP '+r.status);return r.json();}).then(function(data){clearTimeout(timer);resolve(data);},function(e){clearTimeout(timer);reject(e);});
    });
  }
  return {expired:expired,describe:describe,read:read,save:save,fetchIndex:fetchIndex};
})();
