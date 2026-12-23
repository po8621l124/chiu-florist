"""依 data/*.json 把後台可改的內容直接寫進 HTML（Google 不必跑 JS 就讀得到）。
只替換 <!--key--> 與 <!--/key--> 之間的內容；同一個 key 可以出現在多處，全部一起更新。"""
import json
import os
import re
from datetime import date, datetime, timedelta, timezone
from html import escape
from urllib.parse import quote

SITE = 'https://po8621l124.github.io/chiu-florist'
IG = 'https://www.instagram.com/chiu.florist/'


def load(name):
    with open(f'data/{name}.json', encoding='utf-8') as f:
        return json.load(f)


def esc(s):
    return escape('' if s is None else str(s))


def img(it, sizes, alt, extra='loading="lazy"'):
    """響應式圖片：原圖寬超過 1.15 倍才提供 480／960 縮圖（和 process_images.py 一致）"""
    n = re.sub(r'\.webp$', '', str(it['image']))
    W = int(it.get('width') or 0)
    srcset = [f'../image/chiu/{t}/{n}.webp {t}w' for t in (480, 960) if W > t * 1.15]
    attr = ''
    if srcset:
        srcset.append(f'../image/chiu/{n}.webp {W}w')
        attr = f' srcset="{esc(", ".join(srcset))}" sizes="{sizes}" onerror="this.onerror=null;this.removeAttribute(\'srcset\')"'
    return (f'<img src="../image/chiu/{esc(it["image"])}"{attr} alt="{esc(alt)}"'
            f' width="{W or ""}" height="{it.get("height") or ""}" {extra}>')


def block(items, indent):
    pad = ' ' * indent
    return '\n' + ''.join(pad + i + '\n' for i in items) + pad[:-4] if items else ''


def lines(s):
    return [l.strip() for l in str(s or '').splitlines() if l.strip()]


def share_img(it):
    """社群分享圖：有原始 jpg 用 jpg（相容性最好），否則用 webp"""
    stem = re.sub(r'\.webp$', '', str(it['image']))
    name = stem + '.jpg' if os.path.exists(f'image/chiu/{stem}.jpg') else it['image']
    return f'{SITE}/image/chiu/{name}'


def put(path, parts, attrs=None):
    with open(path, encoding='utf-8', newline='') as f:
        src = f.read()
    out = src
    for key, html in parts.items():
        pat = re.compile(rf'(<!--{key}-->).*?(<!--/{key}-->)', re.S)
        if not pat.search(out):
            raise SystemExit(f'{path} 找不到 <!--{key}--> 標記')
        out = pat.sub(lambda m: m.group(1) + html + m.group(2), out)
    for pattern, value in (attrs or {}).items():
        out = re.sub(pattern, lambda m: m.group(1) + value + m.group(2), out)
    if out != src:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        print('已更新', path)



# ---------- 共用選單與頁尾（直接寫進每頁 HTML，不靠 JS 產生） ----------
# 改選單或頁尾只要改這裡，存檔後所有頁面（含作品頁、404）會一起更新。
FB = 'https://www.facebook.com/p/Chiuflorist-100071734697100/'
MAP = 'https://maps.app.goo.gl/vDrGoTvrZcqEives8'   # Google 地圖（商家檔案）
FB_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M14.5 3H17v3.5h-2.2a1 1 0 0 0-1 1V10H17l-.5 3.5h-2.7V21h-3.6v-7.5H8V10h2.2V7a4 4 0 0 1 4-4z"/></svg>'
IG_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/></svg>'
NAV = [  # (連結, 中文, 英文, 是否顯示在上方選單)
    ('index.html', '首頁', 'Home', False),
    ('about.html', '關於', 'About', True),
    ('works.html#portfolio', '作品', 'Works', True),
    ('lessons.html', '花藝課程', 'Lessons', True),
    ('contact.html', '聯絡', 'Contact', True),
]
YEAR = datetime.now(timezone(timedelta(hours=8))).year


def header_html(page):
    cur = lambda href: ' aria-current="page"' if href.split('#')[0] == page else ''
    nav = ''.join(f'<li><a href="{h}"{cur(h)}><b>{zh}</b><i>{en}</i></a></li>' for h, zh, en, show in NAV if show)
    menu = ''.join(f'<li><a href="{h}" style="--i:{i}"{cur(h)}><span class="ch_menu_num">{i + 1:02d}</span><b>{zh}</b><i>{en}</i></a></li>'
                   for i, (h, zh, en, _) in enumerate(NAV))
    return (
        '<a class="ch_skip" href="#main">跳到主要內容</a>'
        '<header class="ch_header"><div class="ch_header_in">'
        '<a class="ch_logo" href="index.html" aria-label="CHIU.FLORIST 首頁"><i>Chiu</i><span>FLORIST</span></a>'
        f'<nav class="ch_nav" aria-label="主選單"><ul>{nav}</ul></nav>'
        '<div class="ch_hd_r">'
        f'<a class="ch_hd_ig" href="{IG}" target="_blank" rel="noopener" aria-label="Instagram（另開視窗）">{IG_ICON}</a>'
        f'<a class="ch_hd_ig" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook（另開視窗）">{FB_ICON}</a>'
        '<a class="ch_hd_btn" href="contact.html">預約諮詢</a>'
        '<button class="ch_burger" type="button" aria-expanded="false" aria-controls="ch_menu" aria-label="開啟選單"><span></span><span></span><span></span></button>'
        '</div></div></header>'
        f'<div class="ch_menu" id="ch_menu"><ul>{menu}</ul><div class="ch_menu_info">'
        '<p>台中市西屯區・工作室採預約制</p>'
        f'<p>Instagram <a href="{IG}" target="_blank" rel="noopener">@chiu.florist</a></p>'
        f'<p>Facebook <a href="{FB}" target="_blank" rel="noopener">Chiuflorist</a></p>'
        '</div></div>'
        '<button class="ch_totop" type="button" aria-label="回到頂端"><svg class="ring" viewBox="0 0 54 54" aria-hidden="true"><circle cx="27" cy="27" r="24"/></svg><svg class="arw" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></button>'
        '<div class="ch_chat"><ul class="ch_chat_list" id="ch_chat_list">'
        f'<li><a href="{IG}" target="_blank" rel="noopener"><span>Instagram 私訊</span><i class="ig">{IG_ICON}</i></a></li>'
        f'<li><a href="{FB}" target="_blank" rel="noopener"><span>Facebook 粉專</span><i class="fb">{FB_ICON}</i></a></li>'
        '</ul><button class="ch_chat_btn" type="button" aria-expanded="false" aria-controls="ch_chat_list" aria-label="聯絡我們：Instagram、Facebook">'
        '<svg class="open" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/></svg>'
        '<svg class="close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
        '</button></div>')


def footer_html():
    """頁尾：置中簡約（Logo、選單、地點與社群、版權）"""
    links = ''.join(f'<li><a href="{h}">{zh}</a></li>' for h, zh, _, _ in NAV)
    return (
        '<footer class="ch_footer"><div class="ch_footer_in">'
        '<a class="ch_footer_logo" href="index.html" aria-label="CHIU.FLORIST 首頁"><i>Chiu</i><span>FLORIST</span></a>'
        f'<nav class="ch_footer_nav" aria-label="頁尾選單"><ul>{links}</ul></nav>'
        '<p class="ch_footer_addr">台中市西屯區・工作室採預約制</p>'
        '<p class="ch_footer_sns">'
        f'<a href="{IG}" target="_blank" rel="noopener">Instagram</a><span aria-hidden="true">·</span>'
        f'<a href="{FB}" target="_blank" rel="noopener">Facebook</a><span aria-hidden="true">·</span>'
        f'<a href="{MAP}" target="_blank" rel="noopener">Google 地圖</a></p>'
        f'<div class="ch_footer_c"><p>© {YEAR} CHIU.FLORIST. All rights reserved.</p>'
        '<p>Taichung, Taiwan<span class="ch_footer_time" hidden></span></p></div>'
        '</div></footer>')


def layout(html, page):
    """把舊的 <script src="../js/chiu_layout.js" data-part="..."> 換成標記，再填入選單／頁尾"""
    for part in ('header', 'footer'):
        html = html.replace(f'<script src="../js/chiu_layout.js" data-part="{part}"></script>',
                            f'<!--layout:{part}--><!--/layout:{part}-->')
    page = 'works.html' if page.startswith('works/') else page   # 單一作品頁：選單標示在「作品」
    for part, inner in (('header', header_html(page)), ('footer', footer_html())):
        html = re.sub(rf'(<!--layout:{part}-->).*?(<!--/layout:{part}-->)', lambda m: m.group(1) + inner + m.group(2), html, flags=re.S)
    return html

# ---------- 作品（作品頁、首頁作品精選） ----------
data = load('works')
works = data.get('works') or []


def work_page(w):
    """單一作品頁路徑（相對 html/）：用照片檔名（w_bridal.webp → works/bridal.html），照片不換網址就不會變"""
    stem = re.sub(r'\.webp$', '', str(w['image']))
    return 'works/' + re.sub(r'^w_', '', stem).replace('_', '-').lower() + '.html'


def deeper(html):
    """作品頁放在 html/works/，比其他頁深一層：所有相對連結前面補一個 ../"""
    def fix(u):
        return u if not u or re.match(r'^([a-z][a-z0-9+.-]*:|#|/)', u) else '../' + u

    def attr(m):
        name, val = m.group(1), m.group(2)
        if name == 'srcset':
            val = ', '.join(' '.join([fix(part.split()[0])] + part.split()[1:]) for part in val.split(','))
        else:
            val = fix(val)
        return f'{name}="{val}"'
    return re.sub(r'(?<![\w-])(href|src|srcset)="([^"]*)"', attr, html)


def work_img(w, sizes):
    return img(w, sizes, w['label'] + '｜' + w['title'])


def work_txt(w):
    return f'<div class="ch_work_txt"><i>{esc(w["label"])}</i><h3>{esc(w["title"])}</h3></div>'


def ratio(w):
    """照片寬高比（作品集等高橫排用）"""
    W, H = int(w.get('width') or 0), int(w.get('height') or 0)
    return round(W / H, 3) if W and H else 1


_n = {c['id']: sum(1 for w in works if w['category'] == c['id']) for c in data['categories']}
filters = [f'<li><a href="works.html#portfolio" aria-current="page"><span>全部</span><sup>{len(works)}</sup></a></li>'] + [
    f'<li><a href="works/{esc(c["id"])}.html#portfolio"><span>{esc(c["name"])}</span><sup>{_n[c["id"]]}</sup></a></li>'
    for c in data['categories']]
cards = [
    f'<li class="ch_work" data-cat="{esc(w["category"])}" style="--r:{ratio(w)}">'
    f'<a href="{work_page(w)}" data-cursor="View"><figure>{work_img(w, "(max-width: 768px) 50vw, 33vw")}</figure>{work_txt(w)}</a></li>'
    for w in works]
put('html/works.html', {'works:filter': ''.join(filters), 'works:count': str(len(works)), 'works:grid': block(cards, 16)})

feat = [
    f'<article class="ch_work"><a href="{work_page(w)}" data-cursor="View">'
    f'<figure>{work_img(w, "(max-width: 768px) 70vw, 340px")}</figure>{work_txt(w)}</a></article>'
    for w in works if w.get('featured')]
index_parts = {'works:featured': block(feat, 16)}

# 404 頁：最新 3 件作品，讓走錯路的人有地方去
put('404.html', {'works:latest': block([
    f'<li><a href="{work_page(w)}"><figure>{img(w, "(max-width: 768px) 33vw, 200px", w["label"] + "｜" + w["title"])}</figure>'
    f'<h2>{esc(w["title"])}</h2></a></li>' for w in works[:3]], 16)})

# ---------- 單一作品頁（html/works/*.html，每個作品一頁，讓 Google 能個別收錄） ----------
with open('.github/templates/work.html', encoding='utf-8') as f:
    WORK_TPL = f.read()


def mention_links(text):
    """作品故事裡的 @帳號 → 連到對方 IG（合作品牌比較願意轉發）"""
    return re.sub(r'(?<![\w.])@([A-Za-z0-9_](?:[A-Za-z0-9_.]{0,28}[A-Za-z0-9_])?)',
                  r'<a href="https://www.instagram.com/\1/" target="_blank" rel="noopener">@\1</a>', text)


def story_html(s):
    paras = [p.strip() for p in re.split(r'\n\s*\n', str(s or '')) if p.strip()]
    return ''.join('<p>' + '<br>'.join(mention_links(esc(l.strip())) for l in p.split('\n')) + '</p>' for p in paras)


def short_desc(w):
    text = re.sub(r'@\S+', '', ' '.join(lines(w.get('story'))))
    text = re.sub(r'\s+', ' ', text).strip()
    head = f'{w["label"]}作品｜{w["title"]}。'
    return head + (text[:80] + '…' if len(text) > 80 else text)


def rel_card(w):
    return (f'<article class="ch_work" data-animate-in="up"><a href="{work_page(w)}" data-cursor="View">'
            f'<figure>{work_img(w, "(max-width: 768px) 50vw, 380px")}</figure>{work_txt(w)}</a></article>')


CAT = {c['id']: c for c in data['categories']}
pages = {}
for i, w in enumerate(works):
    name = work_page(w)
    if name in pages:
        raise SystemExit(f'兩個作品用了同一張照片檔名：{w["image"]}')
    prev_w, next_w = works[i - 1], works[(i + 1) % len(works)]
    same = [x for x in works[i + 1:] + works[:i] if x['category'] == w['category']]
    other = [x for x in works[i + 1:] + works[:i] if x['category'] != w['category']]
    url = f'{SITE}/html/{name}'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': '首頁', 'item': f'{SITE}/html/index.html'},
            {'@type': 'ListItem', 'position': 2, 'name': '作品', 'item': f'{SITE}/html/works.html'},
            {'@type': 'ListItem', 'position': 3, 'name': w['title'], 'item': url}]},
        # 作品照片資訊：Google 圖片搜尋會標出作者與來源
        {'@type': 'ImageObject', 'contentUrl': f'{SITE}/image/chiu/{w["image"]}', 'url': url,
         'name': f'{w["label"]}｜{w["title"]}', 'description': short_desc(w),
         'width': w.get('width'), 'height': w.get('height'),
         'creator': {'@type': 'Organization', 'name': 'CHIU.FLORIST', 'url': f'{SITE}/html/index.html'},
         'creditText': 'CHIU.FLORIST'}]}
    land = int(w.get('width') or 0) >= int(w.get('height') or 1) * 1.15
    vals = {
        'title_full': esc(f'{w["title"]}｜{w["label"]}｜CHIU.FLORIST 台中花藝'),
        'title': esc(w['title']), 'label': esc(w['label']), 'cat': quote(str(w['category'])),
        'cat_id': esc(w['category']), 'cat_name': esc(CAT[w['category']]['name']),
        'desc': esc(short_desc(w)), 'url': url, 'og_image': esc(share_img(w)),
        'ld': json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'),
        'land': ' is-land' if land else '',
        'img': work_img(w, '(max-width: 1024px) 100vw, 55vw' if not land else '(max-width: 1200px) 100vw, 1200px').replace('loading="lazy"', 'fetchpriority="high"'),
        'story': story_html(w.get('story')),
        'ig': esc(f'https://www.instagram.com/p/{w["instagram"]}/' if w.get('instagram') else IG),
        'prev_href': work_page(prev_w), 'prev_title': esc(prev_w['title']),
        'prev_img': work_img(prev_w, '96px'), 'next_img': work_img(next_w, '96px'),
        'next_href': work_page(next_w), 'next_title': esc(next_w['title']),
        'related': block([rel_card(x) for x in (same + other)[:3]], 16),
    }
    pages[name] = deeper(layout(re.sub(r'\{\{(\w+)\}\}', lambda m: str(vals[m.group(1)]), WORK_TPL), name))

# ---------- 作品分類頁（html/works/<分類>.html：讓「台中婚禮捧花」這類搜尋有專屬頁面） ----------
with open('.github/templates/category.html', encoding='utf-8') as f:
    CAT_TPL = f.read()
counts = {c['id']: sum(1 for w in works if w['category'] == c['id']) for c in data['categories']}
for c in data['categories']:
    name = f'works/{c["id"]}.html'
    if name in pages:
        raise SystemExit(f'分類 {c["id"]} 和某件作品的頁面撞名：{name}')
    mine = [w for w in works if w['category'] == c['id']]
    url = f'{SITE}/html/{name}'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': '首頁', 'item': f'{SITE}/html/index.html'},
            {'@type': 'ListItem', 'position': 2, 'name': '作品', 'item': f'{SITE}/html/works.html'},
            {'@type': 'ListItem', 'position': 3, 'name': c['name'], 'item': url}]},
        {'@type': 'CollectionPage', 'name': c.get('title') or c['name'], 'url': url, 'description': c.get('intro', ''),
         'hasPart': [{'@type': 'CreativeWork', 'name': w['title'], 'url': f'{SITE}/html/{work_page(w)}'} for w in mine]}]}
    tabs = ''.join(
        f'<li><a href="works/{x["id"]}.html#portfolio"' + (' aria-current="page"' if x['id'] == c['id'] else '')
        + f'><span>{esc(x["name"])}</span><sup>{counts[x["id"]]}</sup></a></li>' for x in data['categories'])
    # 橫幅照片：電腦用該分類第一張橫式作品、手機用第一張直式（沒有就用第一件）
    land = [w for w in mine if int(w.get('width') or 0) > int(w.get('height') or 0)]
    tall = [w for w in mine if int(w.get('height') or 0) >= int(w.get('width') or 0)]
    # 注意：橫幅網址寫在 CSS 變數裡，瀏覽器會以 css/chiu_common.css 的位置來解讀，所以是 ../image（不是 ../../image）
    def bn_url(w, small):
        stem = re.sub(r'\.webp$', '', str(w['image']))
        if small and os.path.exists(f'image/chiu/960/{stem}.webp'):
            return f'../image/chiu/960/{stem}.webp'
        return f'../image/chiu/{w["image"]}'
    vals = {
        'title_full': esc(f'{c.get("title") or c["name"]}作品｜CHIU.FLORIST 台中花藝'),
        'desc': esc(c.get('intro') or f'CHIU.FLORIST {c["name"]}作品。'), 'url': url,
        'og_image': esc(share_img(mine[0])) if mine else esc(f'{SITE}/image/icon/icon-192.png'),
        'ld': json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'),
        'name': esc(c['name']), 'en': esc(c.get('en') or ''), 'intro': esc(c.get('intro') or ''),
        'title': esc(c.get('title') or c['name']), 'count': len(mine),
        'bn': bn_url(next((w for w in mine if w['image'] == c.get('banner')), (land or mine)[0]), False) if mine else '', 'bn_m': bn_url((tall or mine)[0], True) if mine else '',
        'tabs': f'<li><a href="works.html#portfolio"><span>全部</span><sup>{len(works)}</sup></a></li>' + tabs,
        'cards': block([cards[works.index(w)] for w in mine], 16),
    }
    pages[name] = deeper(layout(re.sub(r'\{\{(\w+)\}\}', lambda m: str(vals[m.group(1)]), CAT_TPL), name))

os.makedirs('html/works', exist_ok=True)
for name, html in pages.items():
    path = f'html/{name}'
    old = open(path, encoding='utf-8', newline='').read() if os.path.exists(path) else None
    if html != old:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)
        print('已更新', path)
for old in os.listdir('html/works'):   # 作品刪掉 → 頁面一起移除
    if old.endswith('.html') and f'works/{old}' not in pages:
        os.remove(f'html/works/{old}')
        print('已刪除', f'html/works/{old}')
for old in os.listdir('html'):   # 舊版 html/work-*.html（舊網址改由 404.html 轉到 works/）
    if old.startswith('work-') and old.endswith('.html'):
        os.remove(f'html/{old}')
        print('已刪除', f'html/{old}')

# ---------- 運費與配送（首頁、聯絡頁、聖誕頁） ----------
ship = load('shipping')
dl, free, note = ship['delivery'], ship['free_shipping'], ship['delivery_note']
ship_parts = {
    'ship:lines': f'{esc(dl)}<br>{esc(free)}',
    'ship:notes_p': f'<p>{esc(note)}</p><p>{esc(free)}。</p>',
}
inline = f'{dl[:-1]}，{free}）' if dl.endswith('）') else f'{dl}，{free}'
put('html/contact.html', {'ship:lines': ship_parts['ship:lines'],
                          'ship:notes_li': block([f'<li>{esc(note)}</li>', f'<li>{esc(free)}。</li>'], 24)})

# ---------- 課程頁：常見問題、合作課程紀錄 ----------
faq = [
    f'<dl data-animate-in="up">\n'
    f'                    <dt><button type="button" aria-expanded="false"><b>Q{i}</b><span>{esc(it["q"])}</span><i></i></button></dt>\n'
    f'                    <dd>{"".join(f"<p>{esc(l)}</p>" for l in lines(it["a"]))}</dd>\n'
    f'                </dl>'
    for i, it in enumerate(load('faq').get('items') or [], 1)]

collab_items = load('collab').get('items') or []
collab = []
for i, it in enumerate(collab_items):
    det = ''.join(f'<dt>{esc(d["label"])}</dt><dd>{esc(d["value"])}</dd>' for d in it.get('details') or [])
    en = f'\n                <p>{esc(it["title_en"])}</p>' if it.get('title_en') else ''
    tail = ''
    if i == len(collab_items) - 1:   # 洽談說明與按鈕只放在最後一筆
        tail = (f'\n                <p class="chl_d_note">品牌合作課程同樣採預約制，歡迎私訊洽談。</p>'
                f'\n                <div class="ch_btns">'
                f'\n                    <a class="ch_btn fill" href="{IG}" target="_blank" rel="noopener"><span>私訊洽談合作</span><i></i></a>'
                f'\n                    <a class="ch_btn" href="contact.html?type=lesson"><span>預約課程</span><i></i></a>'
                f'\n                </div>')
    pic = img(it, "(max-width: 768px) 100vw, 50vw", it["title"] + "花藝課程作品", 'class="anima_blur" loading="lazy"')
    collab.append(
        f'<div class="chl_d01">\n'
        f'            <div class="chl_d01_l">\n'
        f'                <figure data-animate-in="fadeIn">{pic}</figure>\n'
        f'            </div>\n'
        f'            <article class="chl_d01_r" data-animate-in="right">\n'
        f'                <b>合作課程紀錄</b>\n'
        f'                <h3>{esc(it["title"])}</h3>{en}\n'
        f'                <p class="chl_d_desc">{esc(it["desc"])}</p>\n'
        f'                <dl>{det}</dl>{tail}\n'
        f'            </article>\n'
        f'        </div>')
# 清單是空的（後台全部刪掉）就整個區塊隱藏
faq_items = load('faq').get('items') or []
faq_ld = ('<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
    {'@type': 'Question', 'name': it['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': '\n'.join(lines(it['a']))}} for it in faq_items]},
    ensure_ascii=False) + '</script>') if faq_items else ''
faq_out = block(faq, 16) if faq else '<style>.chl_f{display: none;}</style>'
collab_out = block(collab, 8) if collab else '<style>#collab{display: none;}</style>'
put('html/lessons.html', {'faq:list': faq_out, 'collab:list': collab_out, 'faq:ld': faq_ld})

# ---------- 聖誕預購（聖誕頁、首頁宣傳區） ----------
fx = load('festival')
WD = '一二三四五六日'


def d(s):
    return date.fromisoformat(str(s)[:10])


def md(s, week=False):
    x = d(s)
    return f'{x.month}/{x.day:02d}' + (f'（{WD[x.weekday()]}）' if week else '')


eb = str(fx['early_bird_end'])[:10]
if not fx.get('pickup') or not fx.get('products'):
    raise SystemExit('festival.json 至少要有一個取件批次和一款商品')
season_end = max(str(p['end'])[:10] for p in fx['pickup'])
products = fx['products']
count = '一兩三四五六七八九十'[len(products) - 1] if 0 < len(products) <= 10 else str(len(products))
year, disc = esc(fx['year']), esc(fx['discount'])
eb_short = md(eb) + ' 前'
# 依今天（台灣時間）決定檔期狀態：Google 讀到的描述、商品狀態要跟著換；GitHub 每天自動跑一次
NOW = datetime.now(timezone(timedelta(hours=8))).date().isoformat()
eb_over, season_over = NOW > eb, NOW > season_end
# 最後一批取件結束後到聖誕節：仍可私訊補訂；聖誕節過後首頁收起聖誕區塊
xmas = f"{str(fx['year'])[:4]}-12-25"
xmas_over = NOW > xmas


def slug(p):
    return re.sub(r'[^a-z0-9]+', '-', str(p.get('name_en') or p['name']).lower()).strip('-') or quote(p['name'])


def price(p):
    return f'NT$ {int(p["price"]):,}'


def specs(p, indent):
    pad = ' ' * indent
    return (f'<dl>\n{pad}    <dt>售價</dt><dd class="price">{price(p)}</dd>\n'
            f'{pad}    <dt>尺寸</dt><dd>{esc(p["size"])}</dd>\n'
            f'{pad}    <dt>材質</dt><dd>{esc(p["material"])}</dd>\n{pad}</dl>')


def alt(p, kind=None):
    return f'《{p["name"]} {p["name_en"]}》{kind or p["category"]}'.replace(' 》', '》')


switch = ("<script>(function(){var n=Date.now(),c=document.documentElement.classList;"
          f"if(n>Date.parse('{eb}T23:59:59+08:00'))c.add('is-eb-end');"
          f"if(n>Date.parse('{season_end}T23:59:59+08:00'))c.add('is-season-end');"
          f"if(n>Date.parse('{xmas}T23:59:59+08:00'))c.add('is-xmas-over');}})();</script>")

fest = {
    'fest:switch': switch,
    'fest:year': year,
    'fest:lead': ''.join(f'<span class="ch_s">{esc(l)}</span>' for l in lines(fx['lead'])),
    'fest:eb_label': f'{md(eb, True)}前預訂',
    'fest:eb_short': eb_short,
    'fest:discount': disc,
    'fest:count': count,
    'fest:pickup_br': '<br>'.join(esc(f'{p["name"]} {md(p["start"], True)}– {md(p["end"], True)}') for p in fx['pickup']),
    'fest:pickup_slash': '／'.join(esc(f'{p["name"]} {md(p["start"], True)}– {md(p["end"], True)}') for p in fx['pickup']),
    'fest:pickup_steps': '，'.join(esc(f'{p["name"]} {md(p["start"])} – {md(p["end"])}') for p in fx['pickup']),
}

items = [
    f'<article class="chx_item" id="{slug(p)}">\n'
    f'                <div class="chx_item_img" data-animate-in="fadeIn">\n'
    f'                    <span class="chx_item_no" aria-hidden="true">{i:02d}</span>\n'
    f'                    <figure>{img(p, "(max-width: 1024px) 100vw, 55vw", alt(p))}</figure>\n'
    f'                </div>\n'
    f'                <div class="chx_item_txt" data-animate-in="up">\n'
    f'                    <b>{esc(p["category"])}</b>\n'
    f'                    <h3>《 {esc(p["name"])} 》<em>{esc(p["name_en"])}</em></h3>\n'
    f'                    <p>{esc(p["desc"])}</p>\n'
    f'                    {specs(p, 20)}\n'
    f'                    <a class="ch_btn fill season-on" href="{IG}" target="_blank" rel="noopener" data-order="{esc(p["name"])}"><span>預訂《{esc(p["name"])}》</span><i></i></a>\n'
    f'                </div>\n'
    f'            </article>'
    for i, p in enumerate(products, 1)]

ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'CHIU.FLORIST {fx["year"]} 聖誕花禮' + ('' if season_over else '預購'),
      'itemListElement': [{'@type': 'ListItem', 'position': i, 'item': {
          '@type': 'Product', 'name': alt(p), 'image': share_img(p),
          'brand': {'@type': 'Brand', 'name': 'CHIU.FLORIST'},
          'offers': {'@type': 'Offer', 'price': str(int(p['price'])), 'priceCurrency': 'TWD',
                     'availability': 'https://schema.org/' + ('SoldOut' if xmas_over else 'LimitedAvailability' if season_over else 'PreOrder'),
                     'url': f'{SITE}/html/christmas.html#{slug(p)}'}}}
          for i, p in enumerate(products, 1)]}
names = '、'.join(f'{p["category"]}《{p["name"]}》' for p in products)
cats = '、'.join(p['category'] for p in products)
if season_over and not xmas_over:
    kind = '聖誕花禮'
    desc = f'CHIU.FLORIST {fx["year"]} 聖誕花禮系列：{names}。預購已結束，來不及預訂的朋友，歡迎私訊詢問補訂。'
    og_desc = f'{cats}{count}款。預購已結束，來不及預訂歡迎私訊詢問補訂。'
elif season_over:
    kind = '聖誕花禮'
    desc = f'CHIU.FLORIST {fx["year"]} 聖誕花禮系列：{names}。本季預購已結束，新的節慶作品會在 Instagram 搶先公布。'
    og_desc = f'{cats}{count}款。本季預購已結束，新的節慶作品請追蹤我們的 Instagram。'
elif eb_over:
    kind = '聖誕花禮預購'
    desc = f'CHIU.FLORIST {fx["year"]} 聖誕花禮預購：{names}。取件：{fest["fest:pickup_steps"]}，台中宅配・自取，預購狀況請私訊詢問。'
    og_desc = f'{cats}{count}款預購中，預購狀況請私訊詢問。'
else:
    kind = '聖誕花禮預購'
    desc = f'CHIU.FLORIST {fx["year"]} 聖誕花禮預購：{names}。{eb_short}預訂{fx["discount"]}，台中宅配・自取。'
    og_desc = f'{cats}{count}款預購中。{eb_short}預訂{fx["discount"]}。'
xmas_page = fx.get('show_page', True)
head = [
    '<!-- 以下由 render_pages.py 依 data/festival.json 產生；檔期日期請在後台「聖誕預購」修改 -->',
    *([] if xmas_page else ['<meta name="robots" content="noindex, follow">']),
    f'<title>{year} {kind}｜台中聖誕花圈・聖誕桌花・聖誕樹花禮｜CHIU.FLORIST</title>',
    switch,
    f'<meta name="description" content="{esc(desc)}">',
    f'<meta property="og:title" content="{year} {kind}｜CHIU.FLORIST 台中花藝工作室">',
    f'<meta property="og:description" content="{esc(og_desc)}">',
    f'<meta property="og:image" content="{share_img(products[0])}">',
    '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False) + '\n</script>',
]
put('html/christmas.html', {
    **{k: v for k, v in fest.items() if k not in ('fest:switch', 'fest:pickup_slash')},
    'fest:head': '\n' + ''.join(f'\t{h}\n' for h in head) + '\t',
    'fest:hero_img': img(products[0], '(max-width: 1024px) 100vw, 55vw', alt(products[0]), 'fetchpriority="high"'),
    'fest:products': block(items, 12).replace('</article>\n            <article', '</article>\n\n            <article'),
    'ship:lines': ship_parts['ship:lines'],
    'ship:notes_p': ship_parts['ship:notes_p'],
}, attrs={r'(data-deadline=")[^"]*(")': f'{eb}T23:59:59+08:00'})

def home_specs(p):
    """首頁卡片規格：售價只在檔期內顯示（檔期結束就不是預購價了）"""
    return specs(p, 24).replace('<dt>售價</dt><dd class="price">', '<dt class="season-on">售價</dt><dd class="price season-on">')


home_cards = [
    f'<li data-animate-in="up" data-tilt>\n'
    f'                    <figure>{img(p, "(max-width: 1024px) 85vw, 33vw", alt(p, "聖誕花禮"))}</figure>\n'
    f'                    <div class="chi_e02_txt">\n'
    f'                        <b>{esc(p["category"])}</b>\n'
    f'                        <h3>《 {esc(p["name"])} 》<em>{esc(p["name_en"])}</em></h3>\n'
    f'                        {home_specs(p)}\n'
    f'                    </div>\n'
    f'                </li>'
    for p in products]
put('html/index.html', {
    **index_parts,
    **{k: v for k, v in fest.items() if k in ('fest:switch', 'fest:year', 'fest:lead', 'fest:eb_label', 'fest:discount', 'fest:pickup_slash')},
    'fest:home_cards': block(home_cards, 16),
    # 後台關掉：整塊包進 <template>，畫面和搜尋引擎都看不到（不只是 CSS 隱藏）
    'fest:home_hide': '' if fx.get('show_home', True) else '<template>',
    'fest:home_end': '' if fx.get('show_home', True) else '</template>',
    'ship:inline': esc(inline),
})

# ---------- 新年花禮（首頁宣傳區；後台「新年花禮」修改） ----------
ny = load('newyear')
if not ny.get('products'):
    raise SystemExit('newyear.json 至少要有一款商品')
ny_eb, ny_end, ny_hide = (str(ny[k])[:10] for k in ('early_bird_end', 'pickup_end', 'hide_after'))
ny_switch = ("<script>(function(){var n=Date.now(),c=document.documentElement.classList;"
             f"if(n>Date.parse('{ny_eb}T23:59:59+08:00'))c.add('is-ny-eb-end');"
             f"if(n>Date.parse('{ny_end}T23:59:59+08:00'))c.add('is-ny-season-end');"
             f"if(n>Date.parse('{ny_hide}T23:59:59+08:00'))c.add('is-ny-over');}})();</script>")


ny_ids = {}
for _p in ny['products']:
    _b = slug(_p)
    _s, _n = _b, 2
    while _s in ny_ids.values():
        _s, _n = f'{_b}-{_n}', _n + 1
    ny_ids[id(_p)] = _s


def ny_slug(p):
    return ny_ids[id(p)]


def ny_card(p):
    rows = [('售價', f'NT$ {int(p["price"]):,}', ' class="price ny-season-on"', ' class="ny-season-on"')]
    rows += [(k, p[f], '', '') for k, f in (('課程', 'lesson'), ('尺寸', 'size'), ('材質', 'material')) if p.get(f)]
    pic = img(p, "(max-width: 1024px) 85vw, 33vw", '《' + p['name'] + '》' + p['category'])
    dl = ''.join(f'\n                            <dt{dc}>{k}</dt><dd{c}>{esc(v)}</dd>' for k, v, c, dc in rows)
    return (f'<li data-animate-in="up" data-tilt>\n'
            f'                    <figure>{pic}</figure>\n'
            f'                    <div class="chi_e02_txt">\n'
            f'                        <b>{esc(p["category"])}</b>\n'
            f'                        <h3>《 {esc(p["name"])} 》<em>{esc(p["name_en"])}</em></h3>\n'
            f'                        <dl>{dl}\n                        </dl>\n'
            f'                        <a class="chi_e02_more" href="newyear.html#{ny_slug(p)}">看完整介紹<span class="ch_sr">：{esc(p["name"])}</span></a>\n'
            f'                    </div>\n'
            f'                </li>')


put('html/index.html', {
    'ny:switch': ny_switch,
    'ny:year': esc(ny['year']),
    'ny:lead': ''.join(f'<span class="ch_s">{esc(l)}</span>' for l in lines(ny['lead'])),
    'ny:eb_label': f'{md(ny_eb, True)}前預訂',
    'ny:discount': esc(ny['discount']),
    'ny:pickup': f'{md(ny["pickup_start"], True)}– {md(ny_end, True)}',
    'ny:lesson': esc(ny.get('lesson_note', '')),
    'ny:cards': block([ny_card(p) for p in ny['products']], 16),
    'ny:home_hide': '' if ny.get('show_home', True) else '<style>.chi_n,.chi_a_ny{display: none;}.hs_box .chi_a_consult{display: inline-flex !important;}</style><template>',
    'ny:home_end': '' if ny.get('show_home', True) else '</template>',
    'ship:inline': esc(inline),
})

ny_page = ny.get('show_page', True)
ny_count = '一兩三四五六七八九十'[len(ny['products']) - 1] if len(ny['products']) <= 10 else str(len(ny['products']))
NY_NOW_EB, NY_NOW_END = NOW > ny_eb, NOW > ny_end


def ny_item(i, p):
    url = f'https://www.instagram.com/p/{p["instagram"]}/' if p.get('instagram') else IG
    rows = [('售價', f'NT$ {int(p["price"]):,}', ' class="price"')]
    rows += [(k, p[f], '') for k, f in (('課程', 'lesson'), ('尺寸', 'size'), ('材質', 'material')) if p.get(f)]
    dl = ''.join(f'\n                            <dt>{k}</dt><dd{c}>{esc(v)}</dd>' for k, v, c in rows)
    paras = ''.join(f'\n                        <p>{esc(l)}</p>' for l in lines(p.get('desc')))
    pic = img(p, "(max-width: 1100px) 100vw, 1000px", '《' + p['name'] + '》' + p['category'])
    return (f'<article class="chx_item" id="{ny_slug(p)}">\n'
            f'                <div class="chx_item_txt chx_item_head" data-animate-in="up">\n'
            f'                    <b>{esc(p["category"])}</b>\n'
            f'                    <h3>《 {esc(p["name"])} 》<em>{esc(p["name_en"])}</em></h3>\n'
            f'                </div>\n'
            f'                <div class="chx_item_img" data-animate-in="fadeIn">\n'
            f'                    <span class="chx_item_no" aria-hidden="true">{i:02d}</span>\n'
            f'                    <figure>{pic}</figure>\n'
            f'                </div>\n'
            f'                <div class="chx_item_txt" data-animate-in="up">\n'
            f'                    <div class="chx_item_desc">{paras}\n                    </div>\n'
            f'                    <div class="chx_item_info">\n'
            f'                        <dl>{dl}\n                        </dl>\n'
            f'                        <div class="ch_btns">\n'
            f'                            <a class="ch_btn fill ny-season-on" href="{IG}" target="_blank" rel="noopener" data-order="{esc(p["name"])}"><span>預訂《{esc(p["name"])}》</span><i></i></a>\n'
            f'                            <a class="ch_btn" href="{url}" target="_blank" rel="noopener"><span>看 IG 貼文</span><i></i></a>\n'
            f'                        </div>\n'
            f'                    </div>\n'
            f'                </div>\n'
            f'            </article>')


ny_names = '、'.join(f'《{p["name"]}》' for p in ny['products'])
ny_y = esc(ny['year'])
if NY_NOW_END:
    ny_kind, ny_desc = '新年花禮', f'CHIU.FLORIST {ny["year"]} 新年花禮系列：{ny_names}。本季預購已結束，新的節慶作品會在 Instagram 搶先公布。'
elif NY_NOW_EB:
    ny_kind, ny_desc = '新年花禮預購', f'CHIU.FLORIST {ny["year"]} 新年花禮預購：{ny_names}。取件 {md(ny["pickup_start"])} – {md(ny_end)}，台中宅配・自取，預購狀況請私訊詢問。'
else:
    ny_kind, ny_desc = '新年花禮預購', f'CHIU.FLORIST {ny["year"]} 新年花禮預購：{ny_names}。{md(ny_eb)} 前預訂{ny["discount"]}，台中宅配・自取。'
ny_ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'CHIU.FLORIST {ny["year"]} {ny_kind}',
         'itemListElement': [{'@type': 'ListItem', 'position': i, 'item': {
             '@type': 'Product', 'name': f'《{p["name"]}》{p["category"]}', 'image': share_img(p),
             'description': (lines(p.get('desc')) or [p['name']])[0],
             'brand': {'@type': 'Brand', 'name': 'CHIU.FLORIST'},
             'offers': {'@type': 'Offer', 'price': str(int(p['price'])), 'priceCurrency': 'TWD',
                        'availability': 'https://schema.org/' + ('SoldOut' if NY_NOW_END else 'PreOrder'),
                        'url': f'{SITE}/html/newyear.html#{ny_slug(p)}'}}}
             for i, p in enumerate(ny['products'], 1)]}
# 新年頁問答（給 AI 搜尋引用；文字都取自頁面上的預訂方式與訂購須知，改那邊時這裡一起改）
ny_qa = [] if NY_NOW_END else [
    ('新年花禮怎麼預訂？', '透過 Instagram 或 Facebook 私訊，告訴我們款式、數量與取件方式。我們會回覆確認訂單內容，並說明後續流程。'),
    *([] if NY_NOW_EB else [('新年花禮有早鳥優惠嗎？', f'{ny_eb[:4]}/{md(ny_eb)} 前預訂{ny["discount"]}。')]),
    ('新年花禮什麼時候取件？', f'取件區間為 {ny_end[:4]}/{md(ny["pickup_start"])} – {ny_end[:4]}/{md(ny_end)}。'),
    ('可以宅配嗎？運費怎麼算？', f'提供宅配與自取，運費另計。{free}。'),
    ('自取地點在哪裡？', '自取地點請私訊詢問。可告知期望日期，我們將盡力為你安排。'),
    ('下單後可以退換嗎？', '花材皆使用當季新鮮花材，花器與材料皆屬特別訂購／製。因需提前預定材料，下單後恕不退換；手工製作繁複，恕不接受急單。'),
    *([('有新年花藝課程嗎？', ny['lesson_note'] + '。')] if ny.get('lesson_note') else []),
]
ny_faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
    {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in ny_qa]}
ny_head = [
    '<!-- 以下由 render_pages.py 依 data/newyear.json 產生；日期請在後台「新年花禮」修改 -->',
    *([] if ny_page else ['<meta name="robots" content="noindex, follow">']),
    f'<title>{ny_y} {ny_kind}｜台中過年花禮・年節掛飾・新年花藝課程｜CHIU.FLORIST</title>',
    ny_switch,
    f'<meta name="description" content="{esc(ny_desc)}">',
    f'<meta property="og:title" content="{ny_y} {ny_kind}｜CHIU.FLORIST 台中花藝工作室">',
    f'<meta property="og:description" content="{esc(ny_desc)}">',
    f'<meta property="og:image" content="{share_img(ny["products"][0])}">',
    '<script type="application/ld+json">\n' + json.dumps(ny_ld, ensure_ascii=False) + '\n</script>',
    *(['<script type="application/ld+json">' + json.dumps(ny_faq, ensure_ascii=False) + '</script>'] if ny_qa else []),
]
put('html/newyear.html', {
    'ny:head': '\n' + ''.join(f'\t{h}\n' for h in ny_head) + '\t',
    'ny:year': ny_y,
    'ny:lead': ''.join(f'<span class="ch_s">{esc(l)}</span>' for l in lines(ny['lead'])),
    'ny:eb_label': f'{md(ny_eb, True)}前預訂',
    'ny:eb_short': md(ny_eb) + ' 前',
    'ny:discount': esc(ny['discount']),
    'ny:count': ny_count,
    'ny:pickup': f'{md(ny["pickup_start"], True)}– {md(ny_end, True)}',
    'ny:pickup_plain': f'{md(ny["pickup_start"])} – {md(ny_end)}',
    'ny:lesson': esc(ny.get('lesson_note', '')),
    'ny:hero_img': img(ny['products'][0], '(max-width: 1024px) 100vw, 55vw', '《' + ny['products'][0]['name'] + '》' + ny['products'][0]['category'], 'fetchpriority="high"'),
    'ny:products': block([ny_item(i, p) for i, p in enumerate(ny['products'], 1)], 12).replace('</article>\n            <article', '</article>\n\n            <article'),
    'ship:lines': ship_parts['ship:lines'],
    'ship:notes_p': ship_parts['ship:notes_p'],
}, attrs={r'(data-deadline=")[^"]*(")': f'{ny_eb}T23:59:59+08:00'})

# ---------- 所有固定頁面套用共用選單與頁尾 ----------
for path in sorted(f'html/{n}' for n in os.listdir('html') if n.endswith('.html') and not n.startswith('work-')) + ['404.html']:
    with open(path, encoding='utf-8', newline='') as f:
        src = f.read()
    out = layout(src, os.path.basename(path))
    if out != src:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        print('已更新', path)

# ---------- llms.txt（給 AI 搜尋看的品牌簡介；內容取自網站現有文字，網址跟著 SITE 走） ----------
season = []
if ny_page:
    season.append(f'- [{ny["year"]} 新年花禮]({SITE}/html/newyear.html)：過年花禮與年節掛飾預購、取件與配送說明')
if xmas_page:
    season.append(f'- [聖誕花禮]({SITE}/html/christmas.html)：聖誕花禮預購、取件與配送說明')
llms = f"""# CHIU.FLORIST

> CHIU.FLORIST 是一間位於台中市西屯區的花藝工作室，以「The Art of Florals and Spaces」為名，從花藝出發，延伸到空間規劃、婚禮佈置與花藝課程。工作室採預約制，所有諮詢與訂購都透過 Instagram 或 Facebook 私訊。

主理人 Harvey（主理人・花藝設計師），2014 年起投入花藝，曾任 Bellavita HoneyDANIELS 花藝師、LOUIS VUITTON 與 PRADA 品牌花藝講師，並在深圳負責華為、騰訊園區與辦公大樓的空間花藝；2023 年起擔任 CHIU.FLORIST 主理人。

## 服務項目

- 訂製花禮：生日、紀念日與節慶花禮，依送禮對象與心意量身設計。
- 婚慶活動視覺佈置：證婚捧花、婚紗拍攝花束，到整場活動的視覺佈置。
- 商業軟裝空間設計：櫥窗、店面與展演空間的花藝佈置與擺飾選品。
- 植物美學・企業商用週花：為企業與商業空間定期更換季節花藝，讓空間保有生命力。
- 花藝課程：節慶主題花藝課、花藝饗宴（與鹽與胡椒餐館合作）與親子花藝，採預約包班，不對外公開招生。
- 專屬黃銅家飾選品：親自挑選的黃銅花器與家飾。

## 主要頁面

- [首頁]({SITE}/html/index.html)：品牌介紹、服務項目、作品精選
- [關於]({SITE}/html/about.html)：品牌理念、主理人 Harvey 與職人歷程、品牌合作、服務流程
- [作品集]({SITE}/html/works.html)：訂製花禮、婚禮、空間佈置、商業週花、活動與課程作品
- [花藝課程]({SITE}/html/lessons.html)：課程形式、預約流程、常見問題
- [聯絡]({SITE}/html/contact.html)：諮詢方式與訂購須知
{chr(10).join(season)}

## 聯絡

- 地區：台中市西屯區（工作室採預約制，地址請私訊詢問）
- Instagram：https://www.instagram.com/chiu.florist/
- Facebook：https://www.facebook.com/p/Chiuflorist-100071734697100/
"""
llms = llms.replace('\n\n\n## 聯絡', '\n\n## 聯絡')
old = open('llms.txt', encoding='utf-8').read() if os.path.exists('llms.txt') else ''
if llms != old:
    with open('llms.txt', 'w', encoding='utf-8', newline='\n') as f:
        f.write(llms)
    print('已更新 llms.txt')

# ---------- sitemap.xml（lastmod＝頁面最後修改日；這次被改到的頁面填今天） ----------
import subprocess

TODAY = datetime.now(timezone(timedelta(hours=8))).date().isoformat()


def lastmod(path):
    changed = subprocess.run(['git', 'status', '--porcelain', '--', path], capture_output=True, text=True).stdout.strip()
    if changed:
        return TODAY
    day = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], capture_output=True, text=True).stdout.strip()
    return day or TODAY


urls = ''.join(f'  <url><loc>{SITE}/html/{p}</loc><lastmod>{lastmod(f"html/{p}")}</lastmod></url>\n'
               for p in [f'{n}.html' for n in ('index', 'about', 'works', 'lessons', 'contact') + (('christmas',) if xmas_page else ()) + (('newyear',) if ny_page else ())] + list(pages))
sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
with open('sitemap.xml', encoding='utf-8') as f:
    old = f.read()
if sitemap != old:
    with open('sitemap.xml', 'w', encoding='utf-8', newline='\n') as f:
        f.write(sitemap)
    print('已更新 sitemap.xml')
