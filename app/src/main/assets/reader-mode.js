/* Presentation only: keep the original nodes, links, scripts and attribution. */
(function (enabled) {
    'use strict';
    if (location.origin !== 'https://scp-wiki-cn.wikidot.com' || window.top !== window) return 'unsupported';
    var id = 'cn07-terminal-layout';
    var old = document.getElementById(id);
    if (!enabled) { if (old) old.remove(); return 'original'; }
    if (old) return old.sheet ? 'applied' : 'unsupported';
    var body = document.querySelector('#page-content');
    if (!body || !document.querySelector('#main-content #page-title')) return 'unsupported';
    var marker = /^(?:项目编号|項目編號|项目等级|項目等級|收容等级|收容等級|特殊收容措施|描述|附录|附錄|附记|附記|补遗|補遺|附件|Item\s*#|Object Class|Special Containment Procedures|Description|Addendum)(?=$|[:：#\s\d一二三四五六七八九十\-])/i;
    var css = `
#page-content { font-size: 17px !important; line-height: 1.78 !important; overflow-wrap: anywhere; }
#page-title { font-size: clamp(23px, 5vw, 32px) !important; line-height: 1.3 !important; margin-block: .65em .8em !important; }
#page-content p { margin-block: .85em !important; }
#page-content h1, #page-content h2, #page-content h3, #page-content h4 { line-height: 1.35 !important; margin-block: 1.35em .55em !important; }
#page-content blockquote { border-inline-start: 3px solid #6e8881 !important; margin-inline: 0 !important; padding-inline: .9em !important; }
#page-content img { max-width: 100% !important; }
#page-content pre { overflow-x: auto; overflow-wrap: normal; }
#page-content sup, #page-content .footnotes-footer { line-height: 1.55; }
@media (max-width: 640px) {
  #main-content { padding-inline: clamp(12px, 3.7vw, 24px) !important; }
  #page-content .scp-image-block { max-width: 100% !important; }
  #page-content .table-wrap { max-width: 100%; overflow-x: auto; }
}
`;
    var marks = [];
    var scan = body.querySelectorAll('p > strong:first-child, p > b:first-child, h2, h3, h4');
    for (var i = 0; i < scan.length; i++) {
        var node = scan[i];
        if (node.closest('table,.footnotes-footer,.page-rate-widget-box')) continue;
        if (marker.test(node.textContent.trim())) marks.push(node);
    }
    // Avoid markup changes: identify section labels by their position with CSS selectors.
    function path(node) {
        var parts = [];
        for (; node !== body; node = node.parentElement) {
            var n = 1;
            for (var prev = node.previousElementSibling; prev; prev = prev.previousElementSibling) n++;
            parts.unshift(node.localName + ':nth-child(' + n + ')');
        }
        return '#page-content > ' + parts.join(' > ');
    }
    if (marks.length) css += marks.slice(0, 90).map(path).join(',\n') + ' { font-weight: 700 !important; border-inline-start: 3px solid #6e8881; padding-inline-start: .46em; }';
    var sheet = document.createElement('style');
    sheet.id = id;
    sheet.textContent = css;
    (document.head || document.documentElement).appendChild(sheet);
    if (!sheet.sheet) { sheet.remove(); return 'unsupported'; }
    return 'applied';
})
