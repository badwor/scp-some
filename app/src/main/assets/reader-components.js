(function () {
  if (location.origin !== 'https://appassets.androidplatform.net' || location.pathname.indexOf('/reading/') !== 0) return;
  var article = document.querySelector('article');
  if (!article || article.hasAttribute('data-components-ready')) return;
  article.setAttribute('data-components-ready', '');
  var frames = article.querySelectorAll('.scip-reader-embed > iframe');
  for (var f = 0; f < frames.length; f++) addReload(frames[f]);
  function addReload(frame) {
    var button = document.createElement('button');
    button.type = 'button'; button.textContent = '重新加载互动';
    button.addEventListener('click', function () {
      var old = frame, next = old.cloneNode(false);
      old.replaceWith(next); frame = next;
    });
    frame.parentNode.insertBefore(button, frame);
  }
  var groups = article.querySelectorAll('.scip-reader-tabs');
  for (var i = 0; i < groups.length; i++) setup(groups[i]);
  function setup(group) {
    var nav, content;
    for (var k = 0; k < group.children.length; k++) {
      var child = group.children[k];
      if (child.classList.contains('scip-reader-tabs-nav')) nav = child;
      if (child.classList.contains('scip-reader-tabs-content')) content = child;
    }
    if (!nav || !content || !nav.children.length || nav.children.length !== content.children.length) return;
    var labels = nav.children, panels = content.children, buttons = [], selected = 0;
    nav.setAttribute('role', 'group'); nav.setAttribute('aria-label', '档案标签页');
    for (var j = 0; j < labels.length; j++) {
      if (labels[j].classList.contains('scip-reader-selected')) selected = j;
      var button = document.createElement('button');
      button.type = 'button'; button.textContent = labels[j].textContent;
      labels[j].textContent = ''; labels[j].appendChild(button); buttons.push(button);
      bind(button, j);
    }
    function bind(button, index) { button.addEventListener('click', function () { activate(index); }); }
    function activate(index) {
      for (var n = 0; n < panels.length; n++) {
        panels[n].hidden = n !== index;
        buttons[n].setAttribute('aria-pressed', n === index ? 'true' : 'false');
      }
    }
    group.scipShowPanel = function (target) {
      for (var n = 0; n < panels.length; n++) if (panels[n].contains(target)) { activate(n); return; }
    };
    activate(selected);
  }
  article.addEventListener('click', function (event) {
    var link = event.target.closest('a[href^="#"]');
    if (!link || !article.contains(link)) return;
    var fragment = link.getAttribute('href').slice(1);
    if (!fragment) return;
    try { fragment = decodeURIComponent(fragment); } catch (_) {}
    var target = document.getElementById(fragment);
    if (!target || !article.contains(target)) return;
    event.preventDefault();
    for (var node = target; node && node !== article; node = node.parentElement) {
      if (node.tagName === 'DETAILS') node.open = true;
      if (node.scipShowPanel) node.scipShowPanel(target);
    }
    target.scrollIntoView({block:'start'});
  });
})();
