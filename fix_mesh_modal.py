#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

P = 'iskorka.html'
s = open(P, encoding='utf-8').read()

# Новый букмарклет для парсинга оценок
BOOKMARKLET = "javascript:(function(){var grades=[];document.querySelectorAll('table tr,.diary-row,.grade-row,[class*=\"grade\"]').forEach(function(row){var cells=row.querySelectorAll('td,.cell');if(cells.length>=3){var date=cells[0].textContent.trim();var subject=cells[1].textContent.trim();var grade=cells[2].textContent.trim();var comment=cells.length>3?cells[3].textContent.trim():'';if(grade.match(/^[2-5]$/)){grades.push({date:date,subject:subject,grade:grade,comment:comment});}}});if(grades.length===0){document.querySelectorAll('.mark,.grade,[data-grade]').forEach(function(el){var grade=el.textContent.trim()||el.getAttribute('data-grade');if(grade&&grade.match(/^[2-5]$/)){var parent=el.closest('tr,.row,.item');if(parent){var text=parent.textContent;var dateMatch=text.match(/\\d{2}\\.\\d{2}\\.\\d{4}|\\d{4}-\\d{2}-\\d{2}/);var date=dateMatch?dateMatch[0]:'';grades.push({date:date,subject:'',grade:grade,comment:''});}}});}if(grades.length===0){alert('❌ Не удалось найти оценки. Убедись, что ты на странице дневника с оценками.');return;}var json=JSON.stringify(grades,null,2);navigator.clipboard.writeText(json).then(function(){alert('✅ Скопировано '+grades.length+' оценок!\\n\\nВернись в Искорку и нажми \"Вставить из буфера\".');}).catch(function(){prompt('Скопируй этот текст:',json);}})();"

# Новое модальное окно
NEW_MODAL = '''<div class="overlay" id="ovMesh"><div class="modal">
  <h2>🏫 Импорт оценок из МЭШ</h2>
  <div class="mbox" id="mStatus">
    <b>Как это работает:</b><br>
    1. Установи «Волшебную кнопку» в закладки<br>
    2. Открой school.mos.ru и войди как ученик<br>
    3. Нажми на закладку — оценки скопируются<br>
    4. Вернись сюда и нажми «Вставить из буфера»
  </div>

  <label>1. Установи «Волшебную кнопку»</label>
  <div style="background:var(--bg0);border:1px dashed var(--bamboo);border-radius:12px;padding:14px;text-align:center;margin:8px 0 16px">
    <a href="''' + BOOKMARKLET + '''" 
       style="display:inline-flex;align-items:center;gap:8px;background:linear-gradient(135deg,var(--gold),var(--amber));color:#3a2a00;padding:10px 18px;border-radius:10px;font-weight:800;font-size:14px;text-decoration:none;box-shadow:0 4px 12px rgba(255,209,102,.3)"
       onclick="alert('Перетащи эту ссылку на панель закладок браузера!\\n\\nПотом открой school.mos.ru и нажми на эту закладку — оценки скопируются автоматически.'); return false;">
      📌 Перетащи меня в закладки
    </a>
    <div style="margin-top:10px;font-size:11.5px;color:var(--muted)">
      Или скопируй код и создай закладку вручную (Ctrl+D):
    </div>
    <textarea id="bmCode" readonly style="width:100%;height:60px;background:var(--surf2);border:1px solid var(--line);border-radius:8px;padding:8px;font-size:10px;font-family:monospace;resize:none;margin-top:6px;cursor:text" onclick="this.select()">''' + BOOKMARKLET + '''</textarea>
  </div>

  <label>2. Вставь оценки из буфера</label>
  <textarea id="mPaste" placeholder="Нажми Ctrl+V, чтобы вставить оценки из буфера обмена..." style="width:100%;height:120px;background:var(--bg0);border:1px solid var(--line);border-radius:12px;padding:12px;font-size:12px;font-family:monospace;resize:vertical;margin-bottom:10px"></textarea>

  <div class="mrow">
    <button class="btn" id="mImport">📥 Вставить из буфера</button>
    <button class="btn ghost" id="mClear">Очистить</button>
  </div>
  
  <div class="syhint" style="margin-top:12px">
    💡 <b>Совет:</b> После первого импорта просто открывай school.mos.ru и нажимай на закладку — новые оценки будут добавляться автоматически.
  </div>
  
  <div class="row" style="margin-top:16px"><button class="btn ghost" data-close>Закрыть</button></div>
</div></div>'''

# Находим начало и конец модального окна МЭШ
start_marker = '<div class="overlay" id="ovMesh">'
end_marker = '<!--ISKORKA-EASY-->'

if start_marker in s and end_marker in s:
    start_idx = s.index(start_marker)
    end_idx = s.index(end_marker)
    
    # Заменяем весь блок между маркерами
    s = s[:start_idx] + NEW_MODAL + '\n\n' + s[end_idx:]
    print('✅ Модальное окно МЭШ заменено на новое с букмарклетом для парсинга оценок')
else:
    print('❌ Не нашел маркеры для замены')
    print(f'   start_marker found: {start_marker in s}')
    print(f'   end_marker found: {end_marker in s}')

# Теперь заменяем JavaScript для МЭШ
old_js_pattern = r'/\* ===== Искорка: МЭШ — [^\n]*\n\(function\(\)\{[\s\S]*?\}\)\(\);'

NEW_JS = '''/* ===== Искорка: МЭШ — импорт через букмарклет ===== */
(function(){
'use strict';
var MKEY='iskorka_mesh_v1';
var mcfg={last:0,imported:0};
try{var r=localStorage.getItem(MKEY);if(r)mcfg=Object.assign(mcfg,JSON.parse(r)||{});}catch(e){}

function mpersist(){try{localStorage.setItem(MKEY,JSON.stringify(mcfg));}catch(e){}}

function paint(){
  var b=document.getElementById('meshBtn');
  if(b){
    var count=mcfg.imported||0;
    b.className='meshchip'+(count>0?'':' off');
    b.innerHTML='<span class="mi">🏫</span><span class="ml">'+(count>0?'МЭШ ('+count+')':'МЭШ')+'</span>';
    b.title=count>0?('Импортировано оценок: '+count):'Нажми, чтобы импортировать оценки из МЭШ';
  }
}

function importGrades(json){
  try{
    var grades=JSON.parse(json);
    if(!Array.isArray(grades)||grades.length===0){
      if(typeof toast==='function') toast('❌ Не удалось распознать оценки');
      return 0;
    }
    
    var have={};
    if(typeof state!=='undefined'){
      (state.grades||[]).forEach(function(g){if(g.meshId)have[String(g.meshId)]=1;});
    }
    
    var fresh=grades.filter(function(m){
      var key=m.date+'_'+m.subject+'_'+m.grade;
      return !have[key];
    });
    
    if(fresh.length===0){
      if(typeof toast==='function') toast('✅ Все оценки уже добавлены');
      return 0;
    }
    
    if(typeof state==='undefined'){
      if(typeof toast==='function') toast('❌ Ошибка: state не определен');
      return 0;
    }
    
    fresh.forEach(function(m){
      var subj=m.subject||'Предмет';
      var grade=Math.max(2,Math.min(5,parseInt(m.grade,10)||2));
      var dateStr=m.date||new Date().toISOString().slice(0,10);
      
      var ts;
      if(dateStr.match(/^\\d{2}\\.\\d{2}\\.\\d{4}$/)){
        var parts=dateStr.split('.');
        ts=new Date(parts[2],parts[1]-1,parts[0]).getTime();
      } else if(dateStr.match(/^\\d{4}-\\d{2}-\\d{2}$/)){
        ts=new Date(dateStr).getTime();
      } else {
        ts=Date.now();
      }
      
      var nb=typeof normBefore==='function' ? normBefore(subj,ts,state.grades) : {avg:0,count:0};
      var res=typeof reactionFor==='function' ? reactionFor(grade,nb.avg,nb.count,subj) : {key:'neutral',msg:'Новая оценка',xp:10,coins:1,mood:5};
      var msg=res.msg+(m.comment?' · '+m.comment:'');
      
      var meshId=dateStr+'_'+subj+'_'+grade;
      
      state.grades.push({
        id:'mesh-'+meshId,
        meshId:meshId,
        source:'mesh',
        subject:subj,
        grade:grade,
        ts:ts,
        reaction:res.key,
        message:msg,
        xp:res.xp,
        coins:res.coins,
        moodDelta:res.mood,
        updated:Date.now()
      });
      
      state.pet.xp+=res.xp;
      state.pet.coins+=res.coins;
      state.pet.mood=Math.max(20,Math.min(100,state.pet.mood+res.mood));
    });
    
    if(typeof recompute==='function') recompute();
    if(typeof save==='function') save();
    if(typeof renderAll==='function') renderAll();
    
    mcfg.imported=(mcfg.imported||0)+fresh.length;
    mcfg.last=Date.now();
    mpersist();
    paint();
    
    if(typeof toast==='function') toast('✅ Импортировано '+fresh.length+' оценок из МЭШ');
    if(typeof confetti==='function') confetti(30);
    if(typeof play==='function') play('coin');
    
    return fresh.length;
  } catch(e){
    if(typeof toast==='function') toast('❌ Ошибка при импорте: '+e.message);
    return 0;
  }
}

var mImport=document.getElementById('mImport');
if(mImport){
  mImport.onclick=function(){
    var text=document.getElementById('mPaste').value.trim();
    if(!text){
      if(typeof toast==='function') toast('Сначала вставь оценки из буфера (Ctrl+V)');
      return;
    }
    importGrades(text);
  };
}

var mClear=document.getElementById('mClear');
if(mClear){
  mClear.onclick=function(){
    document.getElementById('mPaste').value='';
    if(typeof toast==='function') toast('Очищено');
  };
}

var meshBtn=document.getElementById('meshBtn');
if(meshBtn){
  meshBtn.onclick=function(){
    if(typeof openOv==='function') openOv('#ovMesh');
    setTimeout(function(){
      navigator.clipboard.readText().then(function(text){
        if(text&&text.startsWith('[')){
          document.getElementById('mPaste').value=text;
          if(typeof toast==='function') toast('💡 Обнаружены оценки в буфере. Нажми "Вставить из буфера"');
        }
      }).catch(function(){});
    },500);
  };
}

paint();
})();'''

if re.search(old_js_pattern, s):
    s = re.sub(old_js_pattern, NEW_JS, s)
    print('✅ JavaScript МЭШ заменен на новый')
else:
    print('⚠️ Не нашел старый JavaScript МЭШ. Проверяю наличие нового...')
    if 'Импорт через букмарклет' in s:
        print('   ✅ Новый JavaScript уже есть')
    else:
        print('   ❌ JavaScript МЭШ не найден. Добавляю перед </body>')
        if '</body>' in s:
            s = s.replace('</body>', '<script>\n' + NEW_JS + '\n</script>\n</body>')

open(P, 'w', encoding='utf-8').write(s)
print('🎉 Готово! МЭШ теперь работает через букмарклет для парсинга оценок.')
