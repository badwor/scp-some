const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const script = fs.readFileSync('app/src/main/assets/reader-image-status.js', 'utf8');
const nodes = [], images = [], marks = new Set();
const parent = {insertBefore(x) { x.parentNode = this; nodes.push(x); }, removeChild(x) { nodes.splice(nodes.indexOf(x), 1); x.parentNode = null; }};
function image(complete, naturalWidth) {
  const events = {};
  const img = {complete, naturalWidth, parentNode: parent, addEventListener(k, fn) { events[k] = fn; }};
  images.push(img);
  return events;
}
image(true, 0);
image(true, 100);
const delayed = image(false, 0);
const article = {hasAttribute: k => marks.has(k), setAttribute: k => marks.add(k), querySelectorAll: () => images};
const context = {location: {origin: 'https://appassets.androidplatform.net', pathname: '/reading/1.html'}, document: {querySelector: () => article, createElement: () => ({addEventListener() {}})}};
vm.runInNewContext(script, context);
assert.equal(nodes.length, 1);
assert.equal(nodes[0].textContent, '图片加载失败 · 点此重试');
delayed.error(); delayed.error();
assert.equal(nodes.length, 2);
delayed.load();
assert.equal(nodes.length, 1);
vm.runInNewContext(script, context);
assert.equal(nodes.length, 1);
console.log('Reader image status: early and delayed failures, successful loads, and repeated injection verified');
