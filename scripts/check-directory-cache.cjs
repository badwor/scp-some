'use strict';
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const storage=new Map();
let request, failWrite=false, next=0;
const timers=new Map();
const context=vm.createContext({
  localStorage:{getItem:k=>storage.get(k),setItem(k,v){if(failWrite)throw Error('quota');storage.set(k,v);}},
  fetch:(path,opts)=>request(path,opts),AbortController,
  setTimeout(fn){const id=++next;timers.set(id,fn);return id;},clearTimeout:id=>timers.delete(id),
});
vm.runInNewContext(fs.readFileSync('app/src/main/assets/directory-cache.js','utf8'),context);
const cache=context.ScipDirectoryCache;
const now=Date.now(), old=now-8*86400000, rows=['first'];
const valid=Array.isArray;
async function test(){
  assert.equal(cache.read('project',valid),null);
  assert.equal(cache.save('project',old,rows),true);
  assert.deepEqual(Array.from(cache.read('project',valid).data),rows);
  assert.match(cache.describe('上次同步目录',old),/更新于 .*可能过期/);
  assert.doesNotMatch(cache.describe('上次同步目录',now),/可能过期/);
  assert.match(cache.describe('内置目录',0),/更新时间未知/);
  storage.set('bad','{');assert.equal(cache.read('bad',valid),null);
  cache.save('bad',now+3600000,rows);assert.equal(cache.read('bad',valid),null);
  cache.save('bad',now,{});assert.equal(cache.read('bad',valid),null);
  failWrite=true;assert.equal(cache.save('project',now,['new']),false);
  assert.deepEqual(Array.from(cache.read('project',valid).data),['new']);
  assert.deepEqual(JSON.parse(storage.get('project')).data,rows);
  request=async()=>({ok:false,status:502});
  await assert.rejects(cache.fetchIndex('/room-directory/featured'),/HTTP 502/);
  assert.deepEqual(Array.from(cache.read('project',valid).data),['new']);
  request=async(path,opts)=>{assert.equal(path,'/room-directory/featured');assert.equal(opts.cache,'no-store');return {ok:true,json:async()=>({rows})};};
  assert.deepEqual((await cache.fetchIndex('/room-directory/featured')).rows,rows);
  assert.equal(timers.size,0);
  let signal;
  request=(_path,opts)=>{signal=opts.signal;return new Promise(()=>{});};
  const timeout=cache.fetchIndex('/room-directory/featured');
  const [id,fire]=timers.entries().next().value;timers.delete(id);fire();
  await assert.rejects(timeout,/timeout/);assert.equal(signal.aborted,true);
  console.log('PASS directory cache: persistence, stale dates, corrupt storage, refresh and timeout');
}
test().catch(e=>{console.error(e);process.exitCode=1;});
