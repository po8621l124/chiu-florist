"""依 data/*.json 把後台可改的內容直接寫進 HTML（Google 不必跑 JS 就讀得到）。
只替換 <!--key--> 與 <!--/key--> 之間的內容；同一個 key 可以出現在多處，全部一起更新。"""
import json
import os
import re
from datetime import date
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


# ---------- 作品（作品頁、首頁作品精選） ----------
data = load('works')
works = data.get('works') or []


def work_img(w, sizes):
    return img(w, sizes, w['label'] + '｜' + w['title'])


def work_txt(w):
    return f'<div class="ch_work_txt"><i>{esc(w["label"])}</i><h3>{esc(w["title"])}</h3></div>'


filters = ['<li><button type="button" data-filter="all" aria-pressed="true"><span>全部</span><sup></sup></button></li>'] + [
    f'<li><button type="button" data-filter="{esc(c["id"])}" aria-pressed="false"><span>{esc(c["name"])}</span><sup></sup></button></li>'
    for c in data['categories']]
cards = [
    f'<li class="ch_work" data-cat="{esc(w["category"])}" data-ig="{esc(w.get("instagram"))}">'
    f'<button type="button" data-cursor="View"><figure>{work_img(w, "(max-width: 768px) 50vw, 33vw")}</figure>{work_txt(w)}</button>'
    f'<div class="chw_story" hidden>{esc(w.get("story"))}</div></li>'
    for w in works]
put('html/works.html', {'works:filter': ''.join(filters), 'works:count': str(len(works)), 'works:grid': block(cards, 16)})

feat = [
    f'<article class="ch_work"><a href="works.html?cat={quote(str(w["category"]))}#portfolio" data-cursor="View">'
    f'<figure>{work_img(w, "(max-width: 768px) 70vw, 340px")}</figure>{work_txt(w)}</a></article>'
    for w in works if w.get('featured')]
index_parts = {'works:featured': block(feat, 16)}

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
faq_out = block(faq, 16) if faq else '<style>.chl_f{display: none;}</style>'
collab_out = block(collab, 8) if collab else '<style>#collab{display: none;}</style>'
put('html/lessons.html', {'faq:list': faq_out, 'collab:list': collab_out})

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
          f"if(n>Date.parse('{season_end}T23:59:59+08:00'))c.add('is-season-end');}})();</script>")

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

ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'CHIU.FLORIST {fx["year"]} 聖誕花禮預購',
      'itemListElement': [{'@type': 'ListItem', 'position': i, 'item': {
          '@type': 'Product', 'name': alt(p), 'image': share_img(p),
          'brand': {'@type': 'Brand', 'name': 'CHIU.FLORIST'},
          'offers': {'@type': 'Offer', 'price': str(int(p['price'])), 'priceCurrency': 'TWD',
                     'availability': 'https://schema.org/PreOrder', 'url': f'{SITE}/html/christmas.html#{slug(p)}'}}}
          for i, p in enumerate(products, 1)]}
desc = (f'CHIU.FLORIST {fx["year"]} 聖誕花禮預購：' + '、'.join(f'{p["category"]}《{p["name"]}》' for p in products)
        + f'。{eb_short}預訂{fx["discount"]}，台中宅配・自取。')
og_desc = '、'.join(p['category'] for p in products) + f'{count}款預購中。{eb_short}預訂{fx["discount"]}。'
head = [
    '<!-- 以下由 render_pages.py 依 data/festival.json 產生；檔期日期請在後台「聖誕預購」修改 -->',
    f'<title>{year} 聖誕花禮預購｜台中聖誕花圈・聖誕桌花・聖誕樹花禮｜CHIU.FLORIST</title>',
    switch,
    f'<meta name="description" content="{esc(desc)}">',
    f'<meta property="og:title" content="{year} 聖誕花禮預購｜CHIU.FLORIST 台中花藝工作室">',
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

home_cards = [
    f'<li data-animate-in="up" data-tilt>\n'
    f'                    <figure>{img(p, "(max-width: 1024px) 85vw, 33vw", alt(p, "聖誕花禮"))}</figure>\n'
    f'                    <div class="chi_e02_txt">\n'
    f'                        <b>{esc(p["category"])}</b>\n'
    f'                        <h3>《 {esc(p["name"])} 》<em>{esc(p["name_en"])}</em></h3>\n'
    f'                        {specs(p, 24)}\n'
    f'                    </div>\n'
    f'                </li>'
    for p in products]
put('html/index.html', {
    **index_parts,
    **{k: v for k, v in fest.items() if k in ('fest:switch', 'fest:year', 'fest:lead', 'fest:eb_label', 'fest:discount', 'fest:pickup_slash')},
    'fest:home_cards': block(home_cards, 16),
    'fest:home_hide': '' if fx.get('show_home', True) else '<style>.chi_e{display: none;}</style>',
    'ship:inline': esc(inline),
})

# ---------- sitemap.xml（lastmod＝頁面最後修改日；這次被改到的頁面填今天） ----------
import subprocess
from datetime import datetime, timedelta, timezone

TODAY = datetime.now(timezone(timedelta(hours=8))).date().isoformat()


def lastmod(path):
    changed = subprocess.run(['git', 'status', '--porcelain', '--', path], capture_output=True, text=True).stdout.strip()
    if changed:
        return TODAY
    day = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], capture_output=True, text=True).stdout.strip()
    return day or TODAY


urls = ''.join(f'  <url><loc>{SITE}/html/{p}.html</loc><lastmod>{lastmod(f"html/{p}.html")}</lastmod></url>\n'
               for p in ('index', 'about', 'works', 'lessons', 'contact', 'christmas'))
sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
with open('sitemap.xml', encoding='utf-8') as f:
    old = f.read()
if sitemap != old:
    with open('sitemap.xml', 'w', encoding='utf-8', newline='\n') as f:
        f.write(sitemap)
    print('已更新 sitemap.xml')
