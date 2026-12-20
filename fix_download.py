#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys, glob, shutil, importlib.util

spec = importlib.util.spec_from_file_location('ad', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'add_download.py'))
ad = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ad)

P = 'iskorka.html'
NEW = ['Студия сцены', 'iskorka_v2', 'class="grw']

def read(p):
    return open(p, encoding='utf-8', errors='ignore').read()

cur = read(P)
if any(m in cur for m in NEW):
    cands = []
    for p in glob.glob('*.html'):
        if os.path.basename(p) == P:
            continue
        s = read(p)
        if '</html>' not in s or any(m in s for m in NEW):
            continue
        cands.append((os.path.getmtime(p), os.path.getsize(p), p))
    cands.sort(reverse=True)
    if not cands:
        print('❌ Нет бэкапа исходной версии. Покажи: ls -la *.html')
        sys.exit(1)
    src = cands[0][2]
    shutil.copy2(P, P + '.rewrite')
    shutil.copy2(src, P)
    print('↩️  Возвращена исходная версия:', src, '(' + str(os.path.getsize(src)) + ' байт)')
    print('   новая версия сохранена в iskorka.html.rewrite')
    cur = read(P)

if ad.A in cur:
    print('ℹ️ Кнопка «Скачать» уже добавлена')
    sys.exit(0)

shutil.copy2(P, P + '.bak_dl')

if '</html>' in cur:
    k = cur.rindex('</html>') + len('</html>')
    tail = cur[k:].strip()
    cur = cur[:k] + '\n'
    if tail:
        print('🧹 Убран блок после </html> (' + str(len(tail)) + ' символов)')

oa, ob = '<!--IKDL-->', '<!--/IKDL-->'
if oa in cur and ob in cur:
    i = cur.index(oa); j = cur.index(ob) + len(ob)
    cur = cur[:i] + cur[j:]
    print('🧹 Убрана прежняя вкладка-панель')

anchor = '</header>' if '</header>' in cur else ('</nav>' if '</nav>' in cur else None)
extra = ''
if anchor:
    cur = cur.replace(anchor, ad.BTN + '\n' + anchor, 1)
    print('🔩 Кнопка вставлена в шапку перед ' + anchor)
else:
    extra = '<style>#dlBtn{position:fixed;right:16px;bottom:16px;z-index:99}</style>'
    print('🔩 Шапка не найдена — кнопка будет плавающей справа внизу')

if '</body>' not in cur:
    print('❌ В файле нет </body>')
    sys.exit(1)

cur = cur.replace('</body>', ad.A + ad.CSS + extra + ad.MODAL + ad.JS + ad.B + '\n</body>', 1)
open(P, 'w', encoding='utf-8').write(cur)
print('✅ Добавлены кнопка «📲 Скачать» и окно установки с QR')
print('   остальной интерфейс, стили и логика не изменены')
