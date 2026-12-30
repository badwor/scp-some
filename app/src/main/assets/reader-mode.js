/* Extract an allowlisted reading copy from a loaded SCP-CN page. No site code is copied. */
(function () {
    'use strict';
    if (location.origin !== 'https://scp-wiki-cn.wikidot.com' || window.top !== window) return null;
    const root = document.querySelector('#page-content');
    const heading = document.querySelector('#page-title');
    if (!root || !heading || !root.innerText.trim() || root.textContent.length > 500000) return null;
    const allowed = new Set('p div span h1 h2 h3 h4 h5 h6 strong b em i u s del ins sub sup small abbr blockquote pre code ul ol li dl dt dd table thead tbody tfoot tr th td caption hr br img a details summary figure figcaption'.split(' '));
    const skip = 'script,style,link,iframe,object,embed,audio,video,canvas,svg,form,input,button,select,textarea,template,.page-rate-widget-box,.creditRate,.collapsible-block-link,.printuser img';
    const key = /^(?:项目编号|項目編號|项目等级|項目等級|收容等级|收容等級|特殊收容措施|描述|附录|附錄|附记|附記|补遗|補遺|附件|Item\s*#|Object Class|Special Containment Procedures|Description|Addendum)(?=$|[:：#\s\d一二三四五六七八九十\-])/i;
    const output = document.createElement('div');
    let count = 0, limited = !!root.querySelector('iframe,object,embed,canvas,video,audio,.yui-navset,.tabview');
    function url(value) {
        if (!value) return '';
        try { const u = new URL(value, document.baseURI);return u.protocol==='https:'&&!u.username&&!u.password?u.href:''; } catch (_) { return ''; }
    }
    function clean(n, host, depth) {
        if (++count > 16000 || depth > 90) throw Error('content limit');
        if (n.nodeType === 3) { host.appendChild(document.createTextNode(n.data));return; }
        if (n.nodeType !== 1 || n.matches(skip)) return;
        const tag=n.localName, collapse=n.classList.contains('collapsible-block');
        if (collapse) {
            const body=n.querySelector('.collapsible-block-content');
            if (!body) { limited=true;return; }
            const details=document.createElement('details'), title=document.createElement('summary');
            const trigger=n.querySelector('.collapsible-block-folded .collapsible-block-link');
            title.textContent=(trigger?.textContent||'展开附加档案').trim();details.append(title);
            Array.from(body.childNodes).forEach(child=>clean(child,details,depth+1));host.append(details);return;
        }
        const computed=getComputedStyle(n);
        if (n.hidden || computed.display==='none' || computed.visibility==='hidden' || computed.opacity==='0') {limited=true;return;}
        if (!allowed.has(tag)) { Array.from(n.childNodes).forEach(child=>clean(child,host,depth+1));return; }
        const copy=document.createElement(tag);
        if (n.id && /^[\w:.-]{1,100}$/.test(n.id)) copy.id=n.id;
        if (tag==='img') {
            const src=url(n.currentSrc||n.getAttribute('src'));if(!src)return;
            copy.src=src;copy.alt=n.getAttribute('alt')||'';copy.loading='lazy';copy.referrerPolicy='no-referrer';
        }
        if(tag==='a') {
            const link=n.getAttribute('href')||'';
            if(/^#[\w:.-]+$/.test(link))copy.setAttribute('href',link);
            else {const target=url(link);if(target)copy.href=target;else if(link)limited=true;}
        }
        for(const attr of ['rowspan','colspan','start','value']){
            if (!(['th','td'].includes(tag)&&['rowspan','colspan'].includes(attr)) && !(tag==='ol'&&attr==='start') && !(tag==='li'&&attr==='value')) continue;
            const v=n.getAttribute(attr);if(v&&/^\d{1,5}$/.test(v))copy.setAttribute(attr,v);
        }
        if((/^h[1-6]$/.test(tag)||['strong','b'].includes(tag)) && key.test(n.textContent.trim()))copy.className='section-key';
        if(tag==='p' && key.test(n.textContent.trim()))copy.className='archive-section';
        if(tag==='details'&&n.open)copy.open=true;
        Array.from(n.childNodes).forEach(child=>clean(child,copy,depth+1));
        if(tag==='table'){const wrap=document.createElement('div');wrap.className='table-scroll';wrap.append(copy);host.append(wrap);}else host.append(copy);
    }
    try { Array.from(root.childNodes).forEach(n=>clean(n,output,0)); } catch (_) { return null; }
    if(!output.textContent.trim() || output.innerHTML.length>750000)return null;
    const path=location.pathname.replace(/^\//,'');
    return {title: (heading.innerText||document.title||path).trim().slice(0,200), code: /^scp-(?:cn-)?\d+(?:-[a-z]+)?$/i.test(path)?path.toUpperCase():'中文分部档案', html:output.innerHTML, limited:limited, source:location.href};
})()
