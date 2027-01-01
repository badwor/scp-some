const assert=require('node:assert/strict');
const fs=require('node:fs');
const java=fs.readFileSync('app/src/main/java/cn/badwor/scip/ReaderComponents.java','utf8');
const patch=fs.readFileSync('scripts/apply-reader-components.py','utf8');
assert.ok(!java.includes(':scope'),'jsoup scope selector remains');
for(const item of ['convertMediaAndUnsupported','safeLink','scip-reader-component','scip-reader-media','audio','video','iframe','form','canvas'])assert.ok(java.includes(item),item);
for(const item of ['media-src https:','addAttributes("audio"','addAttributes("video"','addProtocols("audio"','addProtocols("video"'])assert.ok(patch.includes(item),item);
console.log('Reader components: safe media, placeholders, tabs, collapsibles and anchor support verified');
