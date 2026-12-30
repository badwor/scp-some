/* Rebuild a static reading copy without executing or copying site code. */
(function () {
    'use strict';
    if(location.origin!=='https://scp-wiki-cn.wikidot.com'||window.top!==window)return null;
    const root=document.querySelector('#page-content'), heading=document.querySelector('#page-title');
    if(!root||!heading||root.textContent.length>500000)return null;
    const allowed=new Set('p div span h1 h2 h3 h4 h5 h6 strong b em i u s del ins sub sup small abbr blockquote pre code ul ol li dl dt dd table thead tbody tfoot tr th td caption hr br a details summary figure figcaption'.split(' '));
    const skip='script,style,link,iframe,object,embed,audio,video,canvas,svg,form,input,button,select,textarea,template,.page-rate-widget-box,.creditRate,.collapsible-block-link,.printuser img';
    const key=/^(?:项目编号|項目編號|项目等级|項目等級|收容等级|收容等級|特殊收容措施|描述|附录|附錄|附记|附記|补遗|補遺|附件|Item\s*#|Object Class|Special Containment Procedures|Description|Addendum)(?=$|[:：#\s\d一二三四五六七八九十\-])/i;
    const dest=document.implementation.createHTMLDocument(''),output=dest.createElement('div');
    const imageBlock='.scp-image-block,.image-block,figure,[data-feature]';
    let count=0,limited=!!root.querySelector('iframe,object,embed,canvas,video,audio,.yui-navset,.tabview');
    function url(value,image=false){
        if(!value)return '';
        try{const u=new URL(value,document.baseURI);if(u.username||u.password)return '';
            if(image&&u.protocol==='http:'&&(!u.port||u.port==='80'))u.protocol='https:';
            return u.protocol==='https:'?u.href:'';
        }catch(_){return '';}
    }
    function raster(value){const u=url(value,true);return u&&/\.(?:png|jpe?g|webp|gif|avif|bmp)$/i.test(new URL(u).pathname)?u:'';}
    function imageSet(value){
        if(!value||value.length>16000)return '';
        const out=[];
        for(const part of value.split(',').slice(0,40)){
            const m=part.trim().match(/^(\S+)(?:\s+(\d+w|\d+(?:\.\d+)?x))?$/);
            if(!m)continue;const u=url(m[1],true);if(u&&!/[\s,]/.test(u))out.push(u+(m[2]?' '+m[2]:''));
        }
        return out.join(', ');
    }
    const first=set=>set.split(',')[0].trim().split(/\s+/)[0];
    function background(value){
        const m=value.match(/^url\((?:"([^"]*)"|'([^']*)'|([^\s()]+))\)$/);
        return m?url(m[1]||m[2]||m[3],true):'';
    }
    function makeImage(src,alt){
        const img=dest.createElement('img');img.src=src;img.alt=alt||'档案图片';img.loading='lazy';img.referrerPolicy='no-referrer';return img;
    }
    function imageLink(src,node){
        const link=dest.createElement('a');link.href=src;link.setAttribute('aria-label','打开图片原文件');link.append(node);return link;
    }
    function image(n){
        const picture=n.parentElement.localName==='picture'?n.parentElement:null;
        const original=raster(n.closest('a[href]')?.getAttribute('href'));
        const lazy=['data-src','data-original','data-lazy-src','data-url'].map(a=>url(n.getAttribute(a),true)).find(Boolean);
        const sets=['data-srcset','data-lazy-srcset','srcset'].map(a=>imageSet(n.getAttribute(a))).find(Boolean)||'';
        const responsive=picture?Array.from(picture.children).filter(s=>s.localName==='source').flatMap(s=>{
            const set=imageSet(s.getAttribute('data-srcset')||s.getAttribute('srcset'));return set?[[s,set]]:[];
        }):[];
        // A component's direct raster link is the static image the reader can actually open.
        const preferOriginal=!!original&&(!!n.closest(imageBlock)||(n.complete&&!n.naturalWidth));
        const src=(preferOriginal?original:'')||lazy||url(n.currentSrc,true)||url(n.getAttribute('src'),true)||first(sets)||first(responsive[0]?.[1]||'')||original;
        if(!src){limited=true;return null;}
        const copy=makeImage(src,n.getAttribute('alt'));
        if(sets&&!preferOriginal){copy.srcset=sets;copy.sizes='(max-width: 720px) 90vw, 650px';}
        let node=copy;
        if(responsive.length&&!preferOriginal){
            const pic=dest.createElement('picture');
            for(const [source,set] of responsive){const s=dest.createElement('source');s.srcset=set;s.sizes='(max-width: 720px) 90vw, 650px';
                for(const a of ['type','media']){const v=source.getAttribute(a);if(v&&v.length<200)s.setAttribute(a,v);}pic.append(s);}
            pic.append(copy);node=pic;
        }
        return n.closest('a[href]')?node:imageLink(src,node);
    }
    function clean(n,host,depth){
        if(++count>16000||depth>90)throw Error('content limit');
        if(n.nodeType===3){host.append(dest.createTextNode(n.data));return;}
        if(n.nodeType!==1||n.matches(skip))return;
        const tag=n.localName;
        if(n.classList.contains('collapsible-block')){
            const body=n.querySelector('.collapsible-block-content');if(!body){limited=true;return;}
            const details=dest.createElement('details'),title=dest.createElement('summary'),trigger=n.querySelector('.collapsible-block-folded .collapsible-block-link');
            title.textContent=(trigger?.textContent||'展开附加档案').trim();details.append(title);Array.from(body.childNodes).forEach(c=>clean(c,details,depth+1));host.append(details);return;
        }
        const computed=getComputedStyle(n);
        if(n.hidden||computed.display==='none'||computed.visibility==='hidden'||computed.opacity==='0'){limited=true;return;}
        if(tag==='img'){const copy=image(n);if(copy)host.append(copy);return;}
        if(tag==='source')return;
        if(!allowed.has(tag)){Array.from(n.childNodes).forEach(c=>clean(c,host,depth+1));return;}
        const copy=dest.createElement(tag);
        if(n.id&&/^[\w:.-]{1,100}$/.test(n.id))copy.id=n.id;
        if(tag==='a'){
            const value=n.getAttribute('href')||'';
            if(/^#[\w:.-]+$/.test(value))copy.setAttribute('href',value);
            else{const link=url(value)||raster(value);if(link)copy.href=link;else if(value)limited=true;}
        }
        const attrs=tag==='th'||tag==='td'?['rowspan','colspan']:tag==='ol'?['start']:tag==='li'?['value']:[];
        for(const a of attrs){const v=n.getAttribute(a);if(v&&/^\d{1,5}$/.test(v))copy.setAttribute(a,v);}
        if((/^h[1-6]$/.test(tag)||tag==='strong'||tag==='b')&&key.test(n.textContent.trim()))copy.className='section-key';
        if(tag==='p'&&key.test(n.textContent.trim()))copy.className='archive-section';
        if(tag==='details'&&n.open)copy.open=true;
        Array.from(n.childNodes).forEach(c=>clean(c,copy,depth+1));
        if(n.closest(imageBlock)&&!copy.querySelector('img')){
            const bg=background(computed.backgroundImage);
            const emptyLink=tag==='a'&&!n.textContent.trim()?raster(n.getAttribute('href')):'';
            const src=emptyLink||bg;
            if(src){const img=makeImage(src,n.getAttribute('aria-label'));copy.insertBefore(n.closest('a[href]')?img:imageLink(src,img),copy.firstChild);}
        }
        if(tag==='table'){const wrap=dest.createElement('div');wrap.className='table-scroll';wrap.append(copy);host.append(wrap);}else host.append(copy);
    }
    try{Array.from(root.childNodes).forEach(n=>clean(n,output,0));}catch(_){return null;}
    const html=output.innerHTML;if((!output.textContent.trim()&&!output.querySelector('img'))||html.length>750000)return null;
    const path=location.pathname.replace(/^\//,'');
    return {title:(heading.innerText||document.title||path).trim().slice(0,200),code:/^scp-(?:cn-)?\d+(?:-[a-z]+)?$/i.test(path)?path.toUpperCase():'中文分部档案',html,limited,source:location.href};
})()
