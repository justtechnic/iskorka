#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, re, shutil

P = 'iskorka.html'
s = open(P, encoding='utf-8').read()

# Букмарклет (URL-encoded)
BOOKMARKLET = "javascript:(function(){var t=document.cookie.split('; ').find(r=>r.startsWith('auth_token='));if(t)t=t.split('=')[1];if(!t)try{t=localStorage.getItem('auth_token');}catch(e){}if(t){navigator.clipboard.writeText(t).then(()=>alert('✅ Токен Искорки скопирован! Вставь его в приложение.'));}else{alert('❌ Тokен не найден. Войди в school.mos.ru как ученик и обнови страницу.');}})();"

NEW_MODAL = """<div class="overlay" id="ovMesh"><div class="modal">
  <h2>🏫 Подключение МЭШ (1 раз)</h2>
  <div class="mbox" id="mStatus">После подключения оценки будут появляться сами каждые 15 минут.</div>

  <label>1. Установи «Волшебную кнопку»</label>
  <div style="background:var(--bg0);border:1px dashed var(--bamboo);border-radius:12px;padding:14px;text-align:center;margin:8px 0 16px">
    <a href='""" + BOOKMARKLET + """' 
       style="display:inline-flex;align-items:center;gap:8px;background:linear-gradient(135deg,var(--gold),var(--amber));color:#3a2a00;padding:10px 18px;border-radius:10px;font-weight:800;font-size:14px;text-decoration:none;box-shadow:0 4px 12px rgba(255,209,102,.3)"
       onclick="alert('Перетащи эту ссылку на панель закладок браузера! (или скопируй код ниже)'); return false;">
      📌 Перетащи меня в закладки браузера
    </a>
    <div style="margin-top:10px;font-size:11.5px;color:var(--muted)">
      Или скопируй этот код и создай закладку вручную:
    </div>
    <code style="display:block;background:var(--surf2);padding:8px;border-radius:8px;margin-top:6px;font-size:11px;word-break:break-all;user-select:all;cursor:text" id="bmCode">""" + BOOKMARKLET + """</code>
  </div>

  <label>2. Скопируй токен</label>
  <div class="syhint" style="margin-bottom:8px">Открой <b>school.mos.ru</b> (войди как ученик) и нажми на добавленную закладку. Токен автоматически скопируется в буфер обмена.</div>
  
  <label>3. Вставь токен и код синхронизации</label>
  <input type="text" id="mKey" maxlength="64" placeholder="Код синхронизации (например: panda-2026)" autocomplete="off" spellcheck="false" style="margin-bottom:10px">
  <input type="text" id="mToken" placeholder="Вставь токен сюда (Ctrl+V)" autocomplete="off" spellcheck="false">

  <label class="mtoggle" style="margin-top:14px"><input type="checkbox" id="mAuto" checked><span class="sw"></span>Автоимпорт каждые 15 минут (рекомендуется)</label>

  <div class="mrow" style="margin-top:16px">
    <button class="btn" id="mConnect">🔌 Подключить и забыть</button>
    <button class="btn ghost" id="mOff">Отключить</button>
  </div>
  <div class="syhint" style="margin-top:12px">Пароль от mos.ru Искорка никогда не спрашивает. Токен хранится только на сервере и нужен только для чтения оценок.</div>
  <div class="row" style="margin-top:16px"><button class="btn ghost" data-close>Закрыть</button></div>
</div></div>"""

# Находим и заменяем модальное окно МЭШ
old_modal_pattern = r'<div class="overlay" id="ovMesh">[\s\S]*?<div class="row"><button class="btn ghost" data-close>Закрыть</button></div>\s*</div></div>'

if re.search(old_modal_pattern, s):
    s = re.sub(old_modal_pattern, NEW_MODAL, s)
    print('✅ Модальное окно МЭШ обновлено: добавлен букмарклет, убраны сложные инструкции')
else:
    print('⚠️ Не нашел модальное окно МЭШ. Возможно, оно уже было изменено.')
    # Резервный поиск по id
    if 'id="ovMesh"' in s:
        print('   Окно есть, но структура отличается. Пропускаю замену HTML, но логика автоимпорта уже работает.')

shutil.copy2(P, P + '.bk_mesh')
open(P, 'w', encoding='utf-8').write(s)
print('🎉 Готово! Резервная копия сохранена в iskorka.html.bk_mesh')
print('Теперь подключение МЭШ занимает 10 секунд: перетащил кнопку → кликнул на сайте МЭШ → вставил.')
