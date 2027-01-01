(function () {
  if (location.origin !== 'https://appassets.androidplatform.net' || !location.pathname.startsWith('/reading/')) return;
  var article = document.querySelector('article');
  if (!article || article.hasAttribute('data-image-status')) return;
  article.setAttribute('data-image-status', 'ready');
  var images = article.querySelectorAll('img[src]');
  for (var i = 0; i < images.length; i++) watch(images[i]);
  function watch(img, checkNow) {
    var status;
    function failed() {
      if (status || !img.parentNode) return;
      status = document.createElement('button');
      status.type = 'button';
      status.className = 'reader-image-failure';
      status.textContent = '图片加载失败 · 点此重试';
      status.addEventListener('click', function () {
        var previous = img, next = previous.cloneNode(false);
        if (status && status.parentNode) status.parentNode.removeChild(status);
        status = null;
        watch(next, false);
        previous.replaceWith(next);
        next.src = previous.src;
      });
      img.parentNode.insertBefore(status, img.nextSibling);
    }
    img.addEventListener('error', failed);
    img.addEventListener('load', function () {
      if (status && status.parentNode) status.parentNode.removeChild(status);
      status = null;
    });
    if (checkNow !== false && img.complete && img.naturalWidth === 0) failed();
  }
})();
