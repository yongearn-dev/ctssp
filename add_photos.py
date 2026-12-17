#!/usr/bin/env python3
"""加相：把相片放入 photos/<活動名稱>/ （例如 photos/主日崇拜/），然後執行  python3 add_photos.py
- 會縮細相片放入 img/，並更新 data.js；活動名稱不存在時會自動新增一個活動。
- 檔名以年份開頭（例如 2024-聖誕.jpg）：相片會同時出現在「教會事工」該年（年份已存在時）。
- 修改活動的簡介、日期，請直接編輯 data.js。需要 Pillow。"""
import json, os, re
from PIL import Image, ImageOps

root = os.path.dirname(os.path.abspath(__file__))
js = os.path.join(root, 'data.js')
data = json.loads(open(js, encoding='utf-8').read().split('=', 1)[1].strip().rstrip(';'))
src = os.path.join(root, 'photos')
for name in sorted(os.listdir(src)):
    folder = os.path.join(src, name)
    if not os.path.isdir(folder):
        continue
    act = next((a for a in data['activities'] if name in (a['title'], a['id'])), None)
    if act is None:
        act = {'id': name, 'title': name, 'en': '', 'date': '', 'desc': '', 'photos': []}
        data['activities'].append(act)
    have = {p['src'] for p in act['photos']}
    for f in sorted(os.listdir(folder)):
        stem, ext = os.path.splitext(f)
        if ext.lower() not in ('.jpg', '.jpeg', '.png', '.webp'):
            continue
        out = f'img/{act["id"]}-{stem}.jpg'
        if out in have:
            continue
        im = ImageOps.exif_transpose(Image.open(os.path.join(folder, f))).convert('RGB')
        im.thumbnail((1600, 1600))
        im.save(os.path.join(root, out), quality=82)
        m = re.match(r'(19|20)\d\d', stem)
        ph = {'src': out, 'w': im.width, 'h': im.height, 'cap': (m.group() + '年') if m else ''}
        act['photos'].append(ph)
        if m and m.group() in data['years']:
            data['years'][m.group()].append(dict(ph))
        print('加入', out)
open(js, 'w', encoding='utf-8').write('window.DATA = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
