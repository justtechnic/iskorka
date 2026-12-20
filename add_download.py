#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
add_download.py — добавляет на сайт только кнопку «Скачать» и окно установки.
  python3 add_download.py            # добавить
  python3 add_download.py --revert   # убрать
"""
import os, sys, shutil

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'iskorka.html')
A, B = '<!--ISKDL2-->', '<!--/ISKDL2-->'

BTN = A + '<button id="dlBtn" type="button" title="Скачать приложение на телефон или компьютер">📲 Скачать</button>' + B

CSS = '''<style>
#dlBtn{display:inline-flex;align-items:center;gap:7px;background:linear-gradient(135deg,var(--gold),var(--amber));
border:1px solid var(--gold);border-radius:999px;padding:6px 13px;font-size:12.5px;font-weight:800;color:#3a2a00;
transition:.2s;white-space:nowrap;box-shadow:0 4px 14px rgba(255,209,102,.28)}
#dlBtn:hover{transform:translateY(-1px);filter:brightness(1.1)}
#ovDownload .modal{max-width:440px}
#dlDevice{margin-top:10px}
</style>'''

MODAL = '''<div class="overlay" id="ovDownload"><div class="modal">
<h2>📲 Скачать Искорку</h2>
<div class="qrwrap">
<div class="qrimg" id="dlQrBox"><img id="dlQr" alt="QR-код ссылки на Искорку"></div>
<div class="linkline" id="dlLink"></div>
</div>
<div class="syhint" id="dlDevice"></div>
<ol class="qrsteps" id="dlSteps"></ol>
<div class="syrow">
<button class="btn" id="dlInstall" type="button">📲 Установить</button>
<button class="btn ghost" id="dlCopy" type="button">Скопировать ссылку</button>
</div>
<div class="syhint">Бесплатно · около 1 МБ · iPhone, Android, Windows, macOS, Linux. Иконка появится на рабочем столе, оценки и питомец останутся общими.</div>
<div class="row"><button class="btn ghost" type="button" id="dlClose">Закрыть</button></div>
</div></div>'''

JS = r'''<script>
(function(){
'use strict';
var D=document,ov=D.getElementById('ovDownload');
if(!ov)return;
var ua=navigator.userAgent||'',pl=(navigator.userAgentData&&navigator.userAgentData.platform)||navigator.platform||'';
var isIPad=/Macintosh/.test(ua)&&navigator.maxTouchPoints>1;
var isIOS=/iPhone|iPad|iPod/.test(ua)||isIPad,isAndroid=/Android/.test(ua);
var isMac=!isIOS&&/Mac/.test(pl+ua),isWin=/Win/.test(pl+ua);
var isSaf=/Safari/.test(ua)&&!/Chrome|Chromium|CriOS|Edg|YaBrowser|OPR/.test(ua);
var isFF=/Firefox|FxiOS/.test(ua);
var osKey=isIOS?'ios':isAndroid?'android':isWin?'windows':isMac?'macos':'linux';
var osName={ios:'iPhone / iPad',android:'Android',windows:'Windows',macos:'macOS',linux:'Linux'}[osKey];
var brName=isFF?'Firefox':/YaBrowser/.test(ua)?'Яндекс Браузер':/Edg/.test(ua)?'Edge':isSaf?'Safari':'Chrome';
var alone=window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
var STEPS={
ios:['Открой этот сайт в Safari (именно в Safari).','Нажми «Поделиться» — квадрат со стрелкой вверх.','Выбери «На экран „Домой“».','Нажми «Добавить» — панда появится на рабочем столе.'],
android:['Открой сайт в Chrome.','Нажми «Установить» ниже или меню ⋮ → «Установить приложение».','Подтверди установку.','Иконка появится на рабочем столе и в списке приложений.'],
windows:['Открой сайт в Chrome или Edge.','Нажми «Установить» ниже или иконку ⊕ в адресной строке.','Подтверди «Установить».','Закрепи окно на панели задач.'],
macos:['Chrome или Edge: нажми «Установить» ниже.','Safari: меню «Файл» → «Добавить в Dock» (macOS Sonoma и новее).','Подтверди.','Запускай панду из Dock или Launchpad.'],
linux:['Открой сайт в Chrome, Chromium или Brave.','Нажми «Установить» ниже или меню ⋮ → «Установить страницу как приложение».','Подтверди.','Ярлык появится в меню приложений.']};
var deferred=null;
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;paint();});
window.addEventListener('appinstalled',function(){deferred=null;paint();
if(typeof confetti==='function')confetti(50);
if(typeof toast==='function')toast('Искорка установлена 🐼');});
function paint(){
var b=D.getElementById('dlInstall');
b.textContent=alone?'✅ Уже установлено':deferred?'📲 Установить сейчас':'📖 Как установить';
b.disabled=alone;
D.getElementById('dlDevice').innerHTML='Твоё устройство: <b>'+osName+'</b> · '+brName+(alone?' · уже приложение ✅':'');
}
function siteUrl(){
if(location.protocol==='http:'||location.protocol==='https:')return location.origin+'/';
try{var c=JSON.parse(localStorage.getItem('iskorka_sync_v1')||'{}');if(c.server)return c.server.replace(/\/+$/,'')+'/';}catch(e){}
return 'http://127.0.0.1:8000/';
}
function fill(){
var url=siteUrl();
D.getElementById('dlLink').textContent=url;
var img=D.getElementById('dlQr'),box=D.getElementById('dlQrBox');
img.onerror=function(){box.style.display='none';};
img.src=url.replace(/\/$/,'')+'/api/qr?text='+encodeURIComponent(url);
box.style.display='';
var ol=D.getElementById('dlSteps');ol.innerHTML='';
var st=STEPS[osKey];
for(var i=0;i<st.length;i++){var li=D.createElement('li');li.textContent=st[i];ol.appendChild(li);}
paint();
}
function open(){fill();ov.classList.add('open');}
function close(){ov.classList.remove('open');}
D.getElementById('dlBtn').addEventListener('click',open);
D.getElementById('dlClose').addEventListener('click',close);
ov.addEventListener('click',function(e){if(e.target===ov)close();});
D.getElementById('dlInstall').addEventListener('click',function(){
if(alone){if(typeof toast==='function')toast('Ты уже в приложении 🐼');return;}
if(deferred){var d=deferred;deferred=null;
try{d.prompt();}catch(e){paint();return;}
d.userChoice.then(function(c){if(c&&c.outcome==='accepted'&&typeof play==='function')play('buy');paint();}).catch(function(){paint();});}
else{if(typeof toast==='function')toast('Для '+osName+' — шаги ниже 👇');
D.getElementById('dlSteps').scrollIntoView({behavior:'smooth',block:'nearest'});}
});
D.getElementById('dlCopy').addEventListener('click',function(){
var url=siteUrl();
function ok(){if(typeof toast==='function')toast('Ссылка скопирована 📋');}
function fb(){var t=D.createElement('textarea');t.value=url;t.style.position='fixed';t.style.opacity='0';
D.body.appendChild(t);t.select();try{D.execCommand('copy');ok();}catch(e){}D.body.removeChild(t);}
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(url).then(ok).catch(fb);else fb();
});
paint();
})();
</script>'''

def revert(s):
    changed = False
    while A in s and B in s:
        i = s.index(A); j = s.index(B, i) + len(B)
        s = s[:i] + s[j:]; changed = True
    return s, changed

def main():
    s = open(P, encoding='utf-8').read()
    if '--revert' in sys.argv:
        s2, ch = revert(s)
        if ch:
            shutil.copy2(P, P + '.bak_dl')
            open(P, 'w', encoding='utf-8').write(s2)
            print('✅ Кнопка «Скачать» убрана, остальное не тронуто')
        else:
            print('ℹ️ Кнопки «Скачать» в файле нет')
        return
    if A in s:
        print('ℹ️ Кнопка «Скачать» уже добавлена'); return
    shutil.copy2(P, P + '.bak_dl')
    if '</html>' in s:
        k = s.rindex('</html>') + len('</html>')
        tail = s[k:].strip()
        s = s[:k] + '\n'
        if tail:
            print('🧹 Убран блок, дописанный после </html> (' + str(len(tail)) + ' символов)')
    old_a, old_b = '<!--IKDL-->', '<!--/IKDL-->'
    if old_a in s and old_b in s:
        i = s.index(old_a); j = s.index(old_b) + len(old_b)
        s = s[:i] + s[j:]
        print('🧹 Убрана прежняя вкладка-панель')
    if '</header>' not in s or '</body>' not in s:
        print('❌ В файле нет </header> или </body>'); sys.exit(1)
    s = s.replace('</header>', BTN + '\n</header>', 1)
    s = s.replace('</body>', A + CSS + MODAL + JS + B + '\n</body>', 1)
    open(P, 'w', encoding='utf-8').write(s)
    print('✅ В шапку добавлена кнопка «📲 Скачать» + окно установки с QR')
    print('   остальной интерфейс, стили и логика не изменены')

if __name__ == '__main__':
    main()
