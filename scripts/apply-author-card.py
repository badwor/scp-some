from pathlib import Path
import base64,re

repo='https://github.com/badwor/scp-some'
license_url='http://creativecommons.org/licenses/by-sa/3.0/'
thumb=('UklGRo4EAABXRUJQVlA4IIIEAABwFQCdASpIAEgAPslSoUwnpKMiLNZt2PAZCWUA0sUAD4TfKAvBD8j4e1z3X042XTpqppPlI+sTmim8wr6QEpfHVJR7SiuVvdJC77ST7ZPISBbwxvU3jRkVE7qPemg9QqrU8YvVmSr8dSQA0Xpp1OMU0se/dQUir4n0W374dH1ocKJ/iNVVBm2VmXGg1Y9K9Rh/7CJoBMqEbUqc24FjEA3EIIgAsi+RkwdAyRZjz09/URWhYgAA/vzO0M9JafzmA0U6qUkHZfEm/G9pYolOixddmxE2r7J3zux5tWiwOcAKsN+8eHnjuDAcycCxPTfxOTzlg6/Zfzqd/aGnzpTwfqhjXdrOlWJEsYUn/plYfe8EdWn7+kS+uIQA/viPbvodRYfh88fevOZV/7w/v/s//0Sn1XP86Cu3fM7As2a8LwZlcyigdVUQoT3DhTO0KTN8exd3i1NNHcZH+mrRV2ozZiYd9t24GbIS2F+S79J/gWglLWffSSef5A1ZGBMeIdYHEl85syhLR45/2gUce7szjFLcf5brssXkqRlM2WBxvxGy3RUSP4djH9aWHf5+acQ+dc0jkqPst6SIS20CQSNu0ynZ3KTsv6qfsJTCtiK14Q+nElNLmy99p62kHrG5Low1lG6/bT3Aqe60Q0RNGceEOrO9lc4e85qBO44v4Ydcre0mnXM/0bnPKmEcOCo1h/W8xsEG1eQQ+LLkQMhPuYOnI00Up/24dVyYc0pr98GHnNhy/vdnjgu/9wlOPtQAY/+uE9vtaMZys3xnKd+8NuDyB4MPXk8I8jcNXnka7GMqWhLFJqho2e7h9Lxmr+i2SuBsGX5su7U8x11yXQ2HW6wnxsUKGqyBxuoQJat6r7AdDsFrtrex4tHI4saIqF1v2XAApe5QXcUxZRfEZcSrO5HXJIId2yu2snSKe8FBEOkaokkQgp23wcToitjKxfXUmyRiL7dvjwdOmNnSG2HRPFWphM2MTWmUzoPDEeLRN4qdAlu9Nm2pDxXYpbQZpxkjXoHDl8gKSyEMjpUNzn/Vz3Dlziqk+3u4ynb9+f6Gds9yc0nTYExZTDWVpbC5OBaj37milX8/L8c5oGJQpa3LhxlGz3A8xwUDC6nm9/uuQDJkTj0iWV4cxdKqyKM38z9KQGovC1rM0s55v1n4KoMA4tKhZJBdwWGm7sbNSlZmFVdHjp8RzFYGE3OMAoTj2XwnuB7XxieHcN7pAkR79PacWIIAcjnsgZLzvZaVpiAKNeTrmlfXEOd3JRJGIDzwtP1jbe3lMbmIMwrwQ4WZ9Iv+s7cse6q/p6j+FiQ+iF8vQtttyA+Kl/d0mdID14x+LT9l9tfNxiVf97bRuMm35dA2bHt/v2bmiLslH5+esSjXpTLJ8z5FEoJrzelTNMUOXIIHLB+eCJeYkyxno5lwKXizCY4hCxxaO6/TTP8uc8ScZTN5O+4Va6T3/jeyK5KKvS9sKYJFJuqaElOr7S8sRQkkNio2h9CcI+qHB0wzEZtjhRNAv637Mk5OQ6kP1kwth0WL/8I4HGAAAA==')
assert len(base64.b64decode(thumb,validate=True))==1174
html=Path('index.html');s=html.read_text(encoding='utf-8')
card=f'''
<div class="block" id="author-info" aria-labelledby="author-heading">
<h3 id="author-heading">作者信息</h3>
<div class="author-id"><img src="data:image/webp;base64,{thumb}" alt="作者头像" width="56" height="56"><div><strong>悪い世界</strong><small>QQ：2703017282</small></div></div>
<a id="author-repo" href="{repo}">GitHub 仓库<small>github.com/badwor/scp-some</small></a>
<p>该软件遵循 <a id="author-license" href="{license_url}" rel="license">CC BY-SA 3.0</a>（知识共享 署名–相同方式共享 3.0）许可协议。</p>
</div>
'''
anchor=r'(<section\b[^>]*id="settings"[^>]*>.*?)</section>'
s,n=re.subn(anchor,lambda m:m[1]+card+'</section>',s,count=1,flags=re.S);assert n==1
css='''<style>
#author-info .author-id{display:flex;align-items:center;gap:12px;margin:14px 0}
#author-info .author-id img{width:56px;height:56px;object-fit:cover;border:1px solid var(--edge);border-radius:6px}
#author-info .author-id small,#author-repo small{display:block;overflow-wrap:anywhere}
#author-info p{font-size:13px;color:var(--muted);margin:11px 0 0}
#author-license{display:inline;width:auto;min-height:0;padding:0;background:none;border:0;text-decoration:underline;text-underline-offset:2px}
</style>'''
assert s.count('</head>')==1
html.write_text(s.replace('</head>',css+'</head>',1),encoding='utf-8')
main=Path('app/src/main/java/cn/badwor/scip/MainActivity.java');s=main.read_text(encoding='utf-8')
anchor='    boolean terminalNavigation(WebView w,WebResourceRequest r){'
assert s.count(anchor)==1
secure_license=license_url.replace('http:','https:',1)
handler=f'''    private void openAuthorLink(String url){{
        try{{startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW,Uri.parse(url)));}}
        catch(android.content.ActivityNotFoundException | SecurityException e){{notice("无法打开链接");}}
    }}
{anchor}
        if(r.isForMainFrame()&&r.hasGesture()&&HOME.equals(w.getUrl())){{
            String dest=r.getUrl().toString();
            if("{repo}".equals(dest)){{openAuthorLink(dest);return true;}}
            if("{license_url}".equals(dest)||"{secure_license}".equals(dest)){{openAuthorLink("{secure_license}");return true;}}
        }}'''
main.write_text(s.replace(anchor,handler,1),encoding='utf-8')
t=Path('scripts/check-room-directory.py');s=t.read_text(encoding='utf-8')
mark=" $('room-regression').textContent='PASS';"
assert s.count(mark)==1
check=''' const credits=$('author-info'),settings=$('settings');
 ok(settings.lastElementChild===credits&&credits.textContent.includes('悪い世界')&&credits.textContent.includes('2703017282'),'author settings footer');
 ok($('author-repo').href==='https://github.com/badwor/scp-some'&&$('author-license').getAttribute('href')==='http://creativecommons.org/licenses/by-sa/3.0/','settings credits links');
 await credits.querySelector('img').decode();ok(credits.querySelector('img').naturalWidth===72,'settings author thumbnail');
'''
t.write_text(s.replace(mark,check+mark,1),encoding='utf-8')
