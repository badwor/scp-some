const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('app/src/main/assets/anomaly-events.js', 'utf8');
const classList = {
  values: new Set(['motion']),
  contains(name) { return this.values.has(name); },
  add(name) { this.values.add(name); },
  remove(name) { this.values.delete(name); }
};
function element() {
  return { style: {}, hidden: false, children: [],
    append(...nodes) { this.children.push(...nodes); },
    setAttribute() {}, remove() { this.removed = true; },
    animate() { return { cancel() {} }; },
    querySelector(selector) {
      if (selector === 'select') return select;
      if (selector === 'button') return button;
      return element();
    }
  };
}
const button = element(), select = { add() {}, value: 'scramble' };
const main = element(), home = element(), desk = element(), body = element();
body.classList = classList;
const original = '异常效果测试';
const visible = { nodeValue: original, parentElement: { closest: s => s.includes('#anomaly-lab') ? {} : null } };
const outside = { nodeValue: '屏幕外标题', parentElement: visible.parentElement };
const timers = new Map(), logs = [];
let now = 0, sequence = 0;
const document = {
  body, head: element(), hidden: false,
  getElementById: id => ({home, desk}[id] || null),
  querySelector: s => s === 'main' ? main : null,
  createElement: element,
  addEventListener() {},
  createTreeWalker(root) { assert.equal(root, main); const nodes = [visible, outside]; return {nextNode: () => nodes.shift() || null}; },
  createRange() { let node; return {
    selectNodeContents(n) { node = n; },
    getBoundingClientRect() { const top = node === visible ? 600 : 900; return {top, bottom: top + 22, left: 10, right: 100, width: 90, height: 22}; }
  }; }
};
const context = {document, Option: function(){}, NodeFilter: {SHOW_TEXT: 4}, innerHeight: 800, innerWidth: 420,
  MutationObserver: class { observe() {} }, matchMedia: () => ({matches: false}), performance: {now: () => now},
  setTimeout(fn, delay) { timers.set(++sequence, {fn, at: now + delay}); return sequence; },
  clearTimeout(id) { timers.delete(id); }, clearInterval() {}, record: value => logs.push(value)
};
function advance(to) {
  for (;;) {
    const next = [...timers].sort((a,b) => a[1].at-b[1].at)[0];
    if (!next || next[1].at > to) break;
    timers.delete(next[0]); now = next[1].at; next[1].fn();
  }
  now = to;
}
// Expose swallowed setup exceptions in this test only, so a fixture error cannot look like an effect failure.
vm.runInNewContext(source.replace('}catch(_){finish(false);}', '}catch(error){finish(false);throw error;}'), context);
button.onclick();
assert.equal(button.disabled, true);
advance(150);
assert.notEqual(visible.nodeValue, original);
assert.equal(outside.nodeValue, '屏幕外标题');
assert.equal(logs.length, 0);
advance(900);
assert.ok(visible.nodeValue.startsWith('异常效'));
assert.notEqual(visible.nodeValue, original);
advance(1600);
assert.equal(visible.nodeValue, original);
assert.equal(button.disabled, false);
assert.deepEqual(logs, ['异常效果测试 / 乱码重组']);
assert.ok(body.children.some(node => node.className === 'anomaly-toast' && !node.removed));
console.log('Visible text garbles and restores before the notification');
