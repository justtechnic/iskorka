"""
iskorka_server.py — публичный сайт «Искорка» + API синхронизации + МЭШ.
"""
import os
import json
import time
import hashlib
import secrets
import sqlite3
import urllib.parse
from io import BytesIO

from flask import Flask, request, jsonify, send_file, render_template_string

import iskorka_mesh as mesh

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("ISKORKA_DATA", BASE)
os.makedirs(DATA, exist_ok=True)
DB = os.path.join(DATA, "iskorka_cloud.db")
HTML = os.path.join(BASE, "iskorka.html")

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False


# ===== База данных =====
def conn():
    c = sqlite3.connect(DB, timeout=15)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    c = conn()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        created INTEGER);
    CREATE TABLE IF NOT EXISTS grades(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        subject TEXT NOT NULL,
        grade INTEGER NOT NULL,
        date TEXT,
        comment TEXT,
        source TEXT DEFAULT 'manual',
        created INTEGER);
    CREATE TABLE IF NOT EXISTS mesh(
        user_id INTEGER PRIMARY KEY,
        auth_token TEXT NOT NULL,
        student_id TEXT,
        last_pull INTEGER);
    """)
    c.commit()
    c.close()


init_db()


def code_hash(code):
    return hashlib.sha256(code.encode()).hexdigest()[:16]


def get_or_create_user(code):
    c = conn()
    row = c.execute("SELECT id FROM users WHERE code=?", (code,)).fetchone()
    if row:
        c.close()
        return row["id"]
    cur = c.execute("INSERT INTO users(code, created) VALUES(?, ?)",
                    (code, int(time.time())))
    c.commit()
    uid = cur.lastrowid
    c.close()
    return uid


# ===== Маршруты =====
@app.get("/")
def index():
    if os.path.exists(HTML):
        with open(HTML, encoding="utf-8") as f:
            return f.read()
    return "Файл iskorka.html не найден", 500


@app.get("/api/health")
def health():
    c = conn()
    users = c.execute("SELECT COUNT(*) n FROM users").fetchone()["n"]
    grades = c.execute("SELECT COUNT(*) n FROM grades").fetchone()["n"]
    c.close()
    return jsonify(ok=True, app="Искорка", users=users, grades=grades)


@app.post("/api/sync")
def sync():
    d = request.get_json(force=True, silent=True) or {}
    code = str(d.get("code") or "").strip()
    if len(code) < 6:
        return jsonify(error="Код слишком короткий (минимум 6 символов)"), 400
    uid = get_or_create_user(code)
    c = conn()
    rows = c.execute(
        "SELECT subject, grade, date, comment, source FROM grades WHERE user_id=? ORDER BY date DESC",
        (uid,)).fetchall()
    c.close()
    return jsonify(code=code, grades=[dict(r) for r in rows])


@app.post("/api/grades/add")
def add_grade():
    d = request.get_json(force=True, silent=True) or {}
    code = str(d.get("code") or "").strip()
    subject = str(d.get("subject") or "").strip()
    grade = int(d.get("grade") or 0)
    if len(code) < 6 or not subject or grade < 2 or grade > 5:
        return jsonify(error="Неверные данные"), 400
    uid = get_or_create_user(code)
    c = conn()
    c.execute("INSERT INTO grades(user_id, subject, grade, date, comment, source, created) VALUES(?,?,?,?,?,?,?)",
              (uid, subject, grade, d.get("date", time.strftime("%Y-%m-%d")),
               d.get("comment", ""), d.get("source", "manual"), int(time.time())))
    c.commit()
    c.close()
    return jsonify(ok=True)


@app.post("/api/mesh/connect")
def mesh_connect():
    d = request.get_json(force=True, silent=True) or {}
    code = str(d.get("code") or "").strip()
    token = str(d.get("token") or "").strip()
    if len(code) < 6 or len(token) < 10:
        return jsonify(error="Нужен код синхронизации и токен МЭШ"), 400
    result = mesh.test_connection(token)
    if not result["ok"]:
        return jsonify(result), 400
    uid = get_or_create_user(code)
    c = conn()
    c.execute("""INSERT OR REPLACE INTO mesh(user_id, auth_token, student_id, last_pull)
                 VALUES(?,?,?,?)""", (uid, token, result["student_id"], 0))
    c.commit()
    c.close()
    return jsonify(ok=True, student_id=result["student_id"])


@app.post("/api/mesh/pull")
def mesh_pull():
    d = request.get_json(force=True, silent=True) or {}
    code = str(d.get("code") or "").strip()
    if len(code) < 6:
        return jsonify(error="Нужен код синхронизации"), 400
    uid = get_or_create_user(code)
    c = conn()
    row = c.execute("SELECT auth_token FROM mesh WHERE user_id=?", (uid,)).fetchone()
    if not row:
        c.close()
        return jsonify(error="МЭШ не подключён. Сначала привяжи токен."), 400
    try:
        marks = mesh.pull_marks(row["auth_token"], days=30)
    except Exception as e:
        c.close()
        return jsonify(error=f"Ошибка МЭШ: {e}"), 502
    count = 0
    for m in marks:
        exists = c.execute(
            "SELECT id FROM grades WHERE user_id=? AND subject=? AND grade=? AND date=?",
            (uid, m["subject"], m["grade"], m["date"])).fetchone()
        if not exists:
            c.execute("INSERT INTO grades(user_id, subject, grade, date, comment, source, created) VALUES(?,?,?,?,?,?,?)",
                      (uid, m["subject"], m["grade"], m["date"], m["comment"], "mesh", int(time.time())))
            count += 1
    c.execute("UPDATE mesh SET last_pull=? WHERE user_id=?", (int(time.time()), uid))
    c.commit()
    c.close()
    return jsonify(ok=True, imported=count)


@app.get("/api/qr")
def qr():
    text = request.args.get("text", "")
    if not text:
        return jsonify(error="Параметр text обязателен"), 400
    try:
        import qrcode
        img = qrcode.make(text)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return send_file(buf, mimetype="image/png")
    except ImportError:
        return jsonify(error="Библиотека qrcode не установлена"), 500


INVITE_HTML = """<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Искорка — приглашение</title>
<style>
body{font-family:-apple-system,sans-serif;background:linear-gradient(135deg,#1a3a2c,#0c1f16);
 color:#eaf5ec;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;padding:20px}
.card{background:#122b21;border-radius:24px;padding:40px;max-width:420px;text-align:center;
 box-shadow:0 20px 60px rgba(0,0,0,.5)}
h1{margin-top:0;color:#ffd166}
.qr{background:#fff;padding:16px;border-radius:16px;display:inline-block;margin:20px 0}
.qr img{display:block}
.code{font-family:ui-monospace,monospace;font-size:24px;font-weight:700;color:#7fd67f;
 background:#0c1f16;padding:12px 20px;border-radius:12px;margin:16px 0;display:inline-block}
.btn{display:block;background:#3fae6a;color:#fff;padding:14px;border-radius:14px;
 text-decoration:none;font-weight:700;margin-top:16px;font-size:16px}
.btn:hover{background:#2f8a52}
p{color:#9db8a6;line-height:1.6}
</style></head><body><div class="card">
<h1>🐼 Искорка</h1>
<p>Наведи камеру телефона на квадрат — откроется приложение с твоими оценками.</p>
<div class="qr"><img src="/api/qr?text=__URL__" alt="QR" width="200" height="200"></div>
<div class="code">__CODE__</div>
<p>Или открой ссылку на этом устройстве:</p>
<a class="btn" href="/go/__CODE__">📱 Открыть Искорку</a>
</div></body></html>"""


DOWNLOAD_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Искорка — Скачать</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,sans-serif;background:linear-gradient(135deg,#1a3a2c,#0c1f16);color:#eaf5ec;padding:20px}
.container{max-width:700px;margin:0 auto}
.card{background:#122b21;border-radius:24px;padding:36px;margin-bottom:20px;box-shadow:0 20px 60px rgba(0,0,0,.4)}
h1{color:#ffd166;font-size:32px;text-align:center;margin-bottom:8px}
.subtitle{text-align:center;color:#9db8a6;margin-bottom:30px;font-size:15px}
.device{display:flex;align-items:center;gap:20px;background:#0c1f16;border-radius:16px;padding:22px;margin-bottom:14px;border:1px solid #2c5a44;transition:.2s}
.device:hover{border-color:#3fae6a;transform:translateX(4px)}
.icon{font-size:44px}
.info h3{font-size:17px;color:#fff;margin-bottom:6px}
.info p{color:#9db8a6;font-size:13px;line-height:1.5}
.btn{display:inline-block;background:linear-gradient(135deg,#3fae6a,#1f7a4d);color:#fff;padding:10px 20px;border-radius:12px;text-decoration:none;font-weight:700;font-size:13px;margin-top:10px;transition:.2s}
.btn:hover{transform:translateY(-2px);box-shadow:0 8px 20px rgba(63,174,106,.4)}
.home{text-align:center;margin-top:20px}
.home a{color:#7fd67f;text-decoration:none;font-weight:700}
</style>
</head>
<body>
<div class="container">
<div class="card">
<h1>📥 Скачать Искорку</h1>
<p class="subtitle">Установи приложение за 30 секунд на любое устройство</p>

<div class="device">
<span class="icon">📱</span>
<div class="info">
<h3>Телефон / Планшет (любой)</h3>
<p>Открой сайт в браузере → нажми меню (⋮) → «Добавить на главный экран». Иконка с пандой появится рядом с другими приложениями.</p>
<a class="btn" href="/">🐼 Открыть сайт</a>
</div>
</div>

<div class="device">
<span class="icon">💻</span>
<div class="info">
<h3>Компьютер (ПК / Ноутбук)</h3>
<p>Открой сайт → в адресной строке браузера нажми иконку «⊕» или «Установить» → подтверди. Искорка появится как отдельное приложение.</p>
<a class="btn" href="/">🖥 Открыть сайт</a>
</div>
</div>

<div class="device">
<span class="icon">🍎</span>
<div class="info">
<h3>MacBook / iMac</h3>
<p>Открой сайт в Safari или Chrome → Файл → «Добавить на панель инструментов» или «Установить приложение». Готово!</p>
<a class="btn" href="/">🍏 Открыть сайт</a>
</div>
</div>

<div class="device">
<span class="icon">🔐</span>
<div class="info">
<h3>Подключение МЭШ (для оценок)</h3>
<p>После установки нажми «🏫 МЭШ» на сайте → вставь токен из браузера → оценки подтянутся автоматически.</p>
<a class="btn" href="/invite">☁️ Синхронизация</a>
</div>
</div>

<div class="home">
<a href="/">← Вернуться на сайт</a>
</div>
</div>
</div>
</body>
</html>"""


@app.get("/download")
def download_page():
    return render_template_string(DOWNLOAD_HTML)


@app.get("/invite")
def invite():
    code = request.args.get("key") or request.args.get("code") or "demo-123456"
    if len(code) < 6:
        code = "demo-123456"
    url = f"https://твой-логин.pythonanywhere.com/go/{code}"
    return render_template_string(INVITE_HTML.replace("__URL__", url).replace("__CODE__", code))


@app.get("/go/<code>")
def go(code):
    if len(code) < 6:
        return "Неверный код", 400
    if os.path.exists(HTML):
        with open(HTML, encoding="utf-8") as f:
            src = f.read()
        inject = f"""<script>
try {{
  localStorage.setItem('iskorka_sync_code', '{code}');
  localStorage.setItem('iskorka_invite_flag', '1');
}} catch(e) {{}}
</script>"""
        return src.replace("</head>", inject + "\n</head>", 1)
    return "Файл iskorka.html не найден", 500


if __name__ == "__main__":
    print("🌐 Сайт «Искорка»: http://127.0.0.1:8000")
    print("   В локальной сети: по твоему IP")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=False)