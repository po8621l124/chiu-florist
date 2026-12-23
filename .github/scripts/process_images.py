"""後台存檔後整理照片：轉 webp、限制長邊、產生 480/960 縮圖、回填 width/height。
處理 data/ 裡所有帶 image 欄位的項目（作品、合作課程紀錄、聖誕花禮、新年花禮）。"""
import json
import os
from PIL import Image, ImageOps

DIR = 'image/chiu'
MAX_SIDE = 2000
THUMBS = (480, 960)  # 原圖寬超過 1.15 倍才做，和頁面 srcset 的判斷一致

# 檔案 → 放照片項目的清單欄位
SOURCES = {'data/works.json': 'works', 'data/collab.json': 'items', 'data/festival.json': 'products', 'data/newyear.json': 'products'}


def process(item, where):
    name = os.path.basename(str(item.get('image') or ''))
    if not name:
        return
    stem, ext = os.path.splitext(name)
    src = os.path.join(DIR, name)
    webp = os.path.join(DIR, stem + '.webp')
    fresh = False

    if os.path.exists(src):
        im = Image.open(src)
        if ext.lower() != '.webp' or max(im.size) > MAX_SIDE:
            jpg = os.path.join(DIR, stem + '.jpg')   # 有原始 jpg 就從 jpg 轉，避免 webp 重複壓縮
            if ext.lower() == '.webp' and os.path.exists(jpg):
                im = Image.open(jpg)
            im = ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
            im.save(webp, 'WEBP', quality=82, method=6)
            fresh = True
    if not os.path.exists(webp):
        print(f'::warning::找不到照片 {name}（{where}：{item.get("title") or item.get("name")}）')
        return

    im = Image.open(webp)
    W, H = im.size
    item['image'], item['width'], item['height'] = stem + '.webp', W, H
    # shortcut: 用同檔名覆蓋上傳 webp 時不會重做縮圖，遇到再手動刪縮圖
    for t in THUMBS:
        out = os.path.join(DIR, str(t), stem + '.webp')
        if W > t * 1.15 and (fresh or not os.path.exists(out)):
            os.makedirs(os.path.dirname(out), exist_ok=True)
            im.convert('RGB').resize((t, round(H * t / W)), Image.LANCZOS).save(out, 'WEBP', quality=80, method=6)
            print('縮圖', out)


for path, key in SOURCES.items():
    if not os.path.exists(path):
        continue
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    before = json.dumps(data, ensure_ascii=False)

    for item in data.get(key, []):
        process(item, path)

    if path == 'data/works.json':   # 作品卡小標沒填就用分類名稱
        cats = {c['id']: c['name'] for c in data.get('categories', [])}
        for w in data['works']:
            if not w.get('label'):
                w['label'] = cats.get(w.get('category'), '')

    if json.dumps(data, ensure_ascii=False) != before:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print('已更新', path)
