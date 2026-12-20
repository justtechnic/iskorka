#!/usr/bin/env python3
# -*- coding: utf-8 -*-

P = 'iskorka.html'
s = open(P, encoding='utf-8').read()

# Проверяем, есть ли уже новый JavaScript
if 'Импорт через букмарклет' in s:
    print('✅ Новый JavaScript МЭШ уже есть в файле')
else:
    # Ищем старый JavaScript МЭШ и заменяем его
    # Используем простую строковую замену вместо regex
    
    # Находим начало скрипта МЭШ
    start_markers = [
        '/* ===== Искорка: МЭШ — авторизация и автоимпорт оценок ===== */',
        '/* ===== Искорка: МЭШ — автоматический фоновый импорт ===== */',
        '/* ===== Искорка: МЭШ'
    ]
    
    start_idx = -1
    for marker in start_markers:
        if marker in s:
            start_idx = s.index(marker)
            break
    
    if start_idx == -1:
        print('⚠️ Не нашел начало JavaScript МЭШ')
        # Попробуем найти по другому признаку
        if 'var MKEY=\'iskorka_mesh_v1\'' in s:
            # Найдем начало функции
            idx = s.index('var MKEY=\'iskorka_mesh_v1\'')
            # Идем назад до начала скрипта
            start_idx = s.rfind('<script>', 0, idx)
            if start_idx != -1:
                start_idx += len('<script>')
    
    if start_idx != -1:
        # Ищем конец скрипта
        end_marker = '})();'
        end_idx = s.find(end_marker, start_idx)
        if end_idx != -1:
            end_idx += len(end_marker)
            
            # Новый JavaScript
            NEW_JS = r"""/* ===== Искорка: МЭШ — импорт через букмарклет ===== */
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
      if(dateStr.match(/^\d{2}\.\d{2}\.\d{4}$/)){
        var parts=dateStr.split('.');
        ts=new Date(parts[2],parts[1]-1,parts[0]).getTime();
      } else if(dateStr.match(/^\d{4}-\d{2}-\d{2}$/)){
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
})();"""
            
            # Заменяем старый JavaScript на новый
            s = s[:start_idx] + NEW_JS + s[end_idx:]
            print('✅ JavaScript МЭШ заменен на новый (импорт через букмарклет)')
        else:
            print('❌ Не нашел конец JavaScript МЭШ')
    else:
        print('❌ Не нашел JavaScript МЭШ. Добавляю новый перед </body>')
        if '</body>' in s:
            NEW_JS = r"""<script>
/* ===== Искорка: МЭШ — импорт через букмарклет ===== */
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
      if(dateStr.match(/^\d{2}\.\d{2}\.\d{4}$/)){
        var parts=dateStr.split('.');
        ts=new Date(parts[2],parts[1]-1,parts[0]).getTime();
      } else if(dateStr.match(/^\d{4}-\d{2}-\d{2}$/)){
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
})();
</script>
"""
            s = s.replace('</body>', NEW_JS + '\n</body>')
            print('✅ JavaScript МЭШ добавлен перед </body>')

open(P, 'w', encoding='utf-8').write(s)
print('🎉 Готово! МЭШ теперь работает через букмарклет для парсинга оценок.')
