import re, shutil, subprocess
s = open('iskorka.html', encoding='utf-8').read()
print('размер:', len(s.encode('utf-8')), 'байт')
print('начало:', s.lstrip()[:15])
print('конец:', s.rstrip()[-7:])
for t in ('style', 'script'):
    print(t, 'открыто', s.count('<' + t), 'закрыто', s.count('</' + t + '>'))
print('секций:', s.count('<section'))
need = ['id="ps"', 'id="glist"', 'id="timeline"', 'class="grw', 'function boot(', 'function renderAll(', 'function bind(', '</html>']
bad = [n for n in need if n not in s]
print('части:', 'всё на месте ✓' if not bad else ('нет: ' + str(bad)))
print('остатки разделителя:', s.count('ISKEOF'))
m = re.search(r'<script>(.*)</script>', s, re.S)
if m:
    open('/tmp/isk.js', 'w', encoding='utf-8').write(m.group(1))
    if shutil.which('node'):
        r = subprocess.run(['node', '--check', '/tmp/isk.js'], capture_output=True, text=True)
        print('JS синтаксис:', 'OK' if r.returncode == 0 else r.stderr[:600])
    else:
        print('JS синтаксис: node не установлен — пропускаю')
