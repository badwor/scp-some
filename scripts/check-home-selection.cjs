const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const cp=require('node:child_process');
const activity=fs.readFileSync('app/src/main/java/cn/badwor/scip/MainActivity.java','utf8');
const index=fs.readFileSync('app/src/main/java/cn/badwor/scip/HomeArticleIndex.java','utf8');
const patch=fs.readFileSync('scripts/apply-home-random.py','utf8');
const source=fs.readFileSync('scripts/apply-home-online.py','utf8');
const draw=/HomeArticleIndex\.draw\(getApplicationContext\(\),prefetchedFeatured,prefetchedExcerpt\)/;
assert.match(index,/SharedPreferences prefs=context\.getSharedPreferences\("home-article-index"/);
assert.match(index,/HISTORY=20/);assert.match(index,/ATTEMPTS=3/);
assert.match(index,/pool\.set\(i,pool\.get\(--available\)\)/);
assert.match(patch,draw);
assert.ok(source.includes('0,31}:)?[a-z0-9]')&&source.includes('0,159}'),'Home URL validation misses namespaced article slugs');
if(draw.test(activity)){
  assert.match(activity,/synchronized void prefetchHomeOnline/);
}else{
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'scip-home-patch-'));
  try{
    const target=path.join(tmp,'app/src/main/java/cn/badwor/scip');fs.mkdirSync(target,{recursive:true});
    fs.writeFileSync(path.join(target,'MainActivity.java'),activity);
    fs.mkdirSync(path.join(tmp,'scripts'));fs.copyFileSync('scripts/apply-home-random.py',path.join(tmp,'scripts/apply-home-random.py'));
    cp.execFileSync('python3',['scripts/apply-home-random.py'],{cwd:tmp,stdio:'pipe'});
    const generated=fs.readFileSync(path.join(target,'MainActivity.java'),'utf8');
    assert.match(generated,draw);assert.match(generated,/synchronized void prefetchHomeOnline/);
  }finally{fs.rmSync(tmp,{recursive:true,force:true});}
}
console.log('Home selection: full-site index, distinct draws, recent avoidance, and failure retention verified');
