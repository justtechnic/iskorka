"""
iskorka_mesh.py — интеграция с МЭШ через официальный закрытый API.
Берёт оценки из школьного дневника по токену ученика (без пароля).
"""
import urllib.request
import urllib.error
import json
from datetime import date, timedelta

MESH_PROFILES = "https://dnevnik.mos.ru/core/api/student_profiles/"
MESH_MARKS = "https://school.mos.ru/api/family/web/v1/marks"


def mesh_request(url, token, timeout=20):
    """Базовый HTTP-запрос к МЭШ."""
    req = urllib.request.Request(url, headers={
        "Auth-Token": token,
        "X-Mes-Subsystem": "familyweb",
        "Accept": "application/json",
        "User-Agent": "Iskorka/1.0"
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def get_student_id(token):
    """Возвращает student_id по токену ученика."""
    profiles = mesh_request(MESH_PROFILES, token)
    if not isinstance(profiles, list) or not profiles:
        raise ValueError("Токен не принадлежит ученику. Нужен аккаунт ребёнка, не родителя.")
    return str(profiles[0]["id"])


def pull_marks(token, days=30):
    """Тянет оценки из МЭШ за последние N дней."""
    sid = get_student_id(token)
    to_d = date.today()
    from_d = to_d - timedelta(days=days)
    url = f"{MESH_MARKS}?student_id={sid}&from={from_d.isoformat()}&to={to_d.isoformat()}"
    data = mesh_request(url, token)
    result = []
    for m in data.get("payload") or []:
        try:
            grade = int(m.get("value"))
        except (TypeError, ValueError):
            continue
        if grade < 2 or grade > 5:
            continue
        result.append({
            "subject": m.get("subject_name") or "Предмет",
            "grade": grade,
            "date": (m.get("created_at") or "")[:10],
            "comment": m.get("comment") or "",
            "control_form": m.get("control_form_name") or "",
            "weight": m.get("weight") or 1,
        })
    return result


def test_connection(token):
    """Проверяет, работает ли токен."""
    try:
        sid = get_student_id(token)
        return {"ok": True, "student_id": sid}
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": f"HTTP {e.code}: токен недействителен или истёк"}
    except urllib.error.URLError as e:
        return {"ok": False, "error": f"Сеть: {e.reason}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}