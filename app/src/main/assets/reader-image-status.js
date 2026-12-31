(function () {
  if (location.origin !== 'https://appassets.androidplatform.net' || !location.pathname.startsWith('/reading/')) return;
  var article = document.querySelector('article');
  if (!article || article.hasAttribute('data-image-status')) return;
  article.setAttribute('data-image-status', 'ready');
  var images = article.querySelectorAll('img[src]');
  for (var i = 0; i < images.length; i++) watch(images[i]);
  function watch(img) {
    var status;
    function failed() {
      if (status || !img.parentNode) return;
      status = document.createElement('span');
      status.className = 'reader-image-failure';
      status.setAttribute('role', 'status');
      status.textContent = '图片加载失败';
      img.parentNode.insertBefore(status, img.nextSibling);
    }
    img.addEventListener('error', failed);
    img.addEventListener('load', function () {
      if (status && status.parentNode) status.parentNode.removeChild(status);
      status = null;
    });
    if (img.complete && img.naturalWidth === 0) failed();
  }
})();
