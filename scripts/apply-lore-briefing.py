from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
button = '<button data-page="lore">SCP 背景设定</button>'
s, n = re.subn(r'(<button\b[^>]*data-page="top"[^>]*>[^<]*</button>)', lambda m: m[0] + button, s)
assert n == 1, 'Missing sidebar TOP entry'
section = '''<section class="page" id="lore" hidden aria-labelledby="lore-title">
  <button class="plain back" type="button">← 返回首页</button>
  <div class="lore-brief">
    <small class="lore-label">CN-07 / ORIENTATION · 01</small>
    <h2 id="lore-title">SCP 背景设定</h2>
    <p>基金会在虚构世界中调查异常、维持收容，并尽可能让公众免受影响。档案是了解这些事件的窗口，不是唯一版本的真相。</p>
    <ul class="lore-directives" aria-label="基金会三项宗旨"><li><strong>控制</strong><small>SECURE</small></li><li><strong>收容</strong><small>CONTAIN</small></li><li><strong>保护</strong><small>PROTECT</small></li></ul>
  </div>
  <h3 class="lore-heading">入门档案</h3>
  <details open><summary><span>01</span> 怎么读一份 SCP 档案</summary><p><strong>项目编号</strong>用来识别档案。<strong>特殊收容措施</strong>写基金会如何管控异常，<strong>描述</strong>写已知的异常性质。实验记录、访谈或附录往往比描述更能解释发生了什么。</p></details>
  <details><summary><span>02</span> 项目等级不等于危险等级</summary><dl><dt>Safe / 安全</dt><dd>收容方式明确，通常能可靠地维持。危险物品也可能是 Safe。</dd><dt>Euclid / 欧几里得</dt><dd>异常行为不够可预测，或目前掌握的信息不足，收容需要更多关注。</dd><dt>Keter / 克特</dt><dd>难以可靠地收容，或维持收容所需资源很高。不一定最危险。</dd><dt>Thaumiel / 塔乌米尔</dt><dd>基金会用来收容或对抗其他异常的项目。</dd></dl><p>部分作品会另外标注风险、扰动程度，或使用自定义等级。</p></details>
  <details><summary><span>03</span> 基金会与其他组织</summary><p>基金会常在站点中研究或收容异常。故事也会写到全球超自然联盟、蛇之手等关注组织。它们对异常的处理方式不同，有时对立，有时合作，具体看作品。</p></details>
  <details><summary><span>04</span> 模因、认知危害与信息危害</summary><dl><dt>模因</dt><dd>能在认知和传播中产生异常效应的信息模式。</dd><dt>认知危害</dt><dd>感知某种图像、声音或其他刺激就可能引发异常。</dd><dt>信息危害</dt><dd>获得或知晓特定信息本身就可能带来危险。</dd></dl><p>这些是常见用法；在个别作品里，术语含义可能有重叠或变化。</p></details>
  <details><summary><span>05</span> 为什么设定会互相矛盾</summary><p>SCP 是协作创作，<strong>没有一条全站统一的时间线</strong>。系列和设定中心可以有自己的连续性。遇到相互矛盾的叙述，先看作品属于哪套设定，而不是急着挑出一个“正确答案”。</p></details>
  <p class="lore-credit">离线导读 · 据 SCP Wiki 的 About The SCP Foundation、Object Classes、Canon Hub 与 Groups of Interest 整理。内容均属虚构。</p>
</section>
'''
s, n = re.subn(r'(<section\b[^>]*id="settings"[^>]*>)', lambda m: section + m[0], s)
assert n == 1, 'Missing settings section anchor'
css = '''<style>
#lore{padding-block:0 40px}
#lore .lore-brief{margin:10px 0 24px;padding:clamp(15px,5vw,26px);border:1px solid var(--edge);border-left:3px solid var(--ink);border-radius:5px;background:var(--panel)}
#lore .lore-label,#lore .lore-directives small{font:11px/1.4 monospace;letter-spacing:.1em}
#lore h2{margin:5px 0 9px}#lore .lore-brief p{margin:0 0 18px;font-size:15px}
#lore .lore-directives{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;list-style:none;margin:0;padding:0}
#lore .lore-directives li{border-top:1px solid var(--edge);padding:8px 0 0;min-width:0}
#lore .lore-directives strong,#lore .lore-directives small{display:block;letter-spacing:0;overflow-wrap:anywhere}
#lore .lore-directives strong,#lore dt{color:var(--ink)}
#lore .lore-heading{font-size:14px;letter-spacing:.12em;margin:0 0 10px;color:var(--muted)}
#lore details{background:var(--panel);border:1px solid var(--edge);border-radius:5px;margin:0 0 9px}
#lore summary{cursor:pointer;padding:12px;min-height:48px;line-height:1.5;overflow-wrap:anywhere}
#lore summary span{font:12px monospace;color:var(--ink);margin-inline:4px 8px}
#lore details[open] summary{border-bottom:1px solid var(--edge)}
#lore details p,#lore dl{margin:12px 14px;font-size:15px}#lore dd{margin:0 0 9px}#lore dt{font-weight:600}
#lore .lore-credit{color:var(--muted);font-size:12px;margin:18px 0 0}
</style>
'''
assert s.count('</head>') == 1
p.write_text(s.replace('</head>',css+'</head>',1), encoding='utf-8')

t = Path('scripts/check-room-directory.py')
s = t.read_text(encoding='utf-8')
mark = " $('room-regression').textContent='PASS';"
assert s.count(mark) == 1
check = ''' prefs.motion=false;apply();
 $('menu').click();nav.querySelector('[data-page=lore]').click();
 for(const a of nav.getAnimations())if(!(a instanceof CSSAnimation))a.finish();
 await tick();
 const lore=$('lore');
 ok(!lore.hidden&&$('home').hidden&&nav.querySelector('[data-page=lore]').getAttribute('aria-current')==='page','lore route');
 const notes=lore.querySelectorAll('details');ok(notes.length===5&&notes[0].open&&!notes[1].open,'lore offline chapters');
 notes[1].querySelector('summary').click();ok(notes[1].open,'lore disclosure');
 lore.querySelector('.back').click();await tick();ok(lore.hidden&&!$('home').hidden,'lore back to home');
'''
t.write_text(s.replace(mark,check+mark,1),encoding='utf-8')
