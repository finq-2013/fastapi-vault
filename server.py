import os, random, sqlite3, uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse

load_dotenv()
SECRET_PIN = os.getenv("ADMIN_PIN", "2013")
app = FastAPI()

baza = sqlite3.connect("passwords.db", check_same_thread=False)
kursor = baza.cursor()
kursor.execute("CREATE TABLE IF NOT EXISTS akkaunty (sait TEXT, login TEXT, parol TEXT, izbrannoe INTEGER DEFAULT 0, kategoriya TEXT DEFAULT 'Игры', zametka TEXT DEFAULT '')")
for col in ["izbrannoe INTEGER DEFAULT 0", "kategoriya TEXT DEFAULT 'Игры'", "zametka TEXT DEFAULT ''"]:
    try:
        kursor.execute(f"ALTER TABLE akkaunty ADD COLUMN {col}")
    except sqlite3.OperationalError:
        pass
baza.commit()

@app.get("/", response_class=HTMLResponse)
def glavnaya(pin: str = "", poisk: str = "", kat: str = "", gen: int = 0):
    if pin != SECRET_PIN:
        err = "<p style='color:#f43f5e;font-weight:bold;margin-top:14px;'>❌ Неверный PIN-код!</p>" if pin != "" else ""
        return (
            "<html><body style='background:#090d16;color:#f8fafc;font-family:Segoe UI,Arial;display:flex;justify-content:center;align-items:center;height:100vh;margin:0;'>"
            "<div style='background:#111827;border:2px solid #7c3aed;border-radius:16px;padding:36px 40px;text-align:center;box-shadow:0 0 25px rgba(124,58,237,0.25);'>"
            "<h2 style='color:#38bdf8;font-size:26px;margin-top:0;'>⚡ ХРАНИЛИЩЕ ПАРОЛЕЙ 2.0 🔒</h2>"
            "<p style='color:#94a3b8;font-size:16px;'>Введи мастер-PIN для доступа:</p>"
            "<form action='/' method='get' style='display:flex;gap:10px;justify-content:center;margin-top:16px;'>"
            "<input type='password' name='pin' placeholder='PIN-код' required style='padding:10px 14px;font-size:17px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;outline:none;'>"
            "<button type='submit' style='background:#7c3aed;color:#fff;font-weight:bold;font-size:17px;border:none;padding:10px 22px;border-radius:8px;cursor:pointer;'>Войти</button>"
            f"</form>{err}</div></body></html>"
        )
    if kat:
        kursor.execute("SELECT rowid, sait, login, parol, COALESCE(izbrannoe,0), COALESCE(kategoriya,'Игры'), COALESCE(zametka,'') FROM akkaunty WHERE sait LIKE ? AND COALESCE(kategoriya,'Игры')=? ORDER BY COALESCE(izbrannoe,0) DESC, rowid DESC", (f"%{poisk}%", kat))
    else:
        kursor.execute("SELECT rowid, sait, login, parol, COALESCE(izbrannoe,0), COALESCE(kategoriya,'Игры'), COALESCE(zametka,'') FROM akkaunty WHERE sait LIKE ? ORDER BY COALESCE(izbrannoe,0) DESC, rowid DESC", (f"%{poisk}%",))
    dannye = kursor.fetchall()

    kursor.execute("SELECT parol FROM akkaunty")
    vse_paroli = [p[0] for p in kursor.fetchall()]
    noviy_parol = "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$", k=12)) if gen == 1 else ""
    podskazka = f"<div style='background:#17153b;border:1px solid #4c1d95;color:#fde047;padding:10px 14px;border-radius:8px;margin-bottom:14px;font-size:16px;'>💡 Сгенерированный пароль: <b style='color:#38bdf8;'>{noviy_parol}</b></div>" if noviy_parol else ""

    spisok_html = ""
    for s in dannye:
        fav = s[4] == 1
        ramka = "border:2px solid #fde047;box-shadow:0 0 12px rgba(253,224,71,0.15);" if fav else "border:1px solid #3b0764;"
        zvezda = "⭐" if fav else "☆"
        sila = "<span style='color:#4ade80;font-size:14px;margin-left:6px;'>[Надёжный]</span>" if len(s[3]) >= 10 else "<span style='color:#fb923c;font-size:14px;margin-left:6px;'>[Короткий]</span>"
        povtor = "<span style='color:#f43f5e;font-weight:bold;font-size:14px;margin-left:6px;'>[⚠️ Повтор!]</span>" if vse_paroli.count(s[3]) > 1 else ""
        zam = f"<div style='color:#94a3b8;font-size:14px;margin-top:8px;padding-top:6px;border-top:1px solid #1e293b;'>📝 Заметка: {s[6]}</div>" if s[6] else ""
        spisok_html += (
            f"<div style='background:#111827;{ramka}color:#f8fafc;font-size:16px;padding:14px 16px;margin:10px 0;border-radius:12px;'>"
            f"<div style='display:flex;flex-wrap:wrap;align-items:center;gap:8px;'>"
            f"<a href='/fav/{s[0]}?pin={pin}' style='text-decoration:none;font-size:20px;'>{zvezda}</a>"
            f"<span style='background:#1e1b4b;border:1px solid #4c1d95;color:#c084fc;padding:3px 10px;border-radius:6px;font-size:13px;font-weight:bold;'>{s[5]}</span>"
            f"<b style='color:#38bdf8;font-size:18px;'>{s[1]}</b>"
            f"<span style='color:#94a3b8;'>| Логин: <b style='color:#e2e8f0;'>{s[2]}</b></span>"
            f"<span style='color:#94a3b8;'>| Пароль:</span>"
            f"<input type='password' id='p_{s[0]}' value='{s[3]}' readonly style='background:#090d16;border:1px solid #334155;border-radius:6px;padding:5px 10px;color:#38bdf8;font-size:16px;width:140px;'>"
            f"{sila}{povtor}"
            f"<button type='button' onclick=\"let x=document.getElementById('p_{s[0]}');x.type=(x.type==='password'?'text':'password');\" style='background:#1e293b;color:#fde047;border:1px solid #475569;font-weight:bold;font-size:14px;padding:6px 10px;border-radius:6px;cursor:pointer;'>👁</button>"
            f"<button type='button' onclick=\"navigator.clipboard.writeText('{s[3]}');this.innerText='✓ Готово!';this.style.background='#22c55e';this.style.color='#090d16';setTimeout(()=>{{this.innerText='Копировать';this.style.background='#1e293b';this.style.color='#38bdf8';}},1500);\" style='background:#1e293b;color:#38bdf8;border:1px solid #38bdf8;font-weight:bold;font-size:14px;padding:6px 12px;border-radius:6px;cursor:pointer;'>Копировать</button>"
            f"<form action='/izmenit/{s[0]}' method='post' style='display:inline-flex;gap:6px;margin:0;'>"
            f"<input type='hidden' name='pin' value='{pin}'>"
            f"<input name='noviy' placeholder='Новый пароль' required style='padding:6px 8px;font-size:14px;border-radius:6px;border:1px solid #334155;background:#090d16;color:#fff;width:125px;'>"
            f"<button type='submit' style='background:#7c3aed;color:#fff;font-weight:bold;font-size:14px;border:none;padding:6px 10px;border-radius:6px;cursor:pointer;'>Обновить</button></form>"
            f"<a href='/udalit/{s[0]}?pin={pin}' style='background:#2e1065;color:#f43f5e;font-weight:bold;font-size:14px;padding:6px 10px;border-radius:6px;text-decoration:none;margin-left:auto;'>Удалить</a>"
            f"</div>{zam}</div>"
        )
    bg_all = "#7c3aed" if kat == "" else "#1e293b"
    bg_igr = "#7c3aed" if kat == "Игры" else "#1e293b"
    bg_poc = "#7c3aed" if kat == "Почта" else "#1e293b"
    bg_soc = "#7c3aed" if kat == "Соцсети" else "#1e293b"
    bg_dru = "#7c3aed" if kat == "Другое" else "#1e293b"

    return (
        "<html><body style='background:#090d16;color:#f8fafc;font-family:Segoe UI,Arial;font-size:16px;padding:28px;max-width:1050px;margin:0 auto;'>"
        "<div style='display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #1e1b4b;padding-bottom:14px;margin-bottom:18px;'>"
        "<div style='display:flex;align-items:center;gap:12px;'>"
        "<h2 style='color:#38bdf8;font-size:24px;margin:0;'>⚡ ХРАНИЛИЩЕ ПАРОЛЕЙ 2.0</h2>"
        f"<span style='background:#1e1b4b;color:#c084fc;font-weight:bold;font-size:14px;padding:4px 12px;border-radius:8px;border:1px solid #4c1d95;'>Записей: {len(dannye)}</span>"
        "</div>"
        "<a href='/' style='background:#2e1065;color:#f43f5e;font-weight:bold;font-size:14px;padding:8px 14px;border-radius:8px;text-decoration:none;'>🔒 Заблокировать</a>"
        "</div>"
        "<div style='margin-bottom:16px;display:flex;flex-wrap:wrap;align-items:center;gap:8px;'>"
        "<span style='color:#94a3b8;font-weight:bold;'>Фильтр:</span>"
        f"<a href='/?pin={pin}' style='color:#f8fafc;background:{bg_all};padding:6px 12px;border-radius:8px;text-decoration:none;font-weight:bold;'>Все</a>"
        f"<a href='/?pin={pin}&kat=Игры' style='color:#38bdf8;background:{bg_igr};padding:6px 12px;border-radius:8px;text-decoration:none;font-weight:bold;'>🎮 Игры</a>"
        f"<a href='/?pin={pin}&kat=Почта' style='color:#fde047;background:{bg_poc};padding:6px 12px;border-radius:8px;text-decoration:none;font-weight:bold;'>📧 Почта</a>"
        f"<a href='/?pin={pin}&kat=Соцсети' style='color:#c084fc;background:{bg_soc};padding:6px 12px;border-radius:8px;text-decoration:none;font-weight:bold;'>💬 Соцсети</a>"
        f"<a href='/?pin={pin}&kat=Другое' style='color:#fb923c;background:{bg_dru};padding:6px 12px;border-radius:8px;text-decoration:none;font-weight:bold;'>📁 Другое</a>"
        "</div>"
        "<form action='/' method='get' style='margin-bottom:16px;display:flex;flex-wrap:wrap;align-items:center;gap:8px;'>"
        f"<input type='hidden' name='pin' value='{pin}'>"
        f"<input name='poisk' value='{poisk}' placeholder='🔍 Поиск игры или сайта...' style='padding:9px 12px;font-size:15px;border-radius:8px;border:1px solid #3b0764;background:#111827;color:#fff;width:230px;'>"
        "<button type='submit' style='background:#38bdf8;color:#090d16;font-weight:bold;font-size:15px;border:none;padding:9px 16px;border-radius:8px;cursor:pointer;'>Найти</button>"
        f"<a href='/?pin={pin}' style='background:#1e293b;color:#94a3b8;font-weight:bold;padding:9px 14px;border-radius:8px;text-decoration:none;'>Сбросить</a>"
        f"<a href='/?pin={pin}&gen=1' style='background:#1e1b4b;border:1px solid #7c3aed;color:#c084fc;font-weight:bold;padding:9px 14px;border-radius:8px;text-decoration:none;'>⚡ Сгенерировать пароль</a>"
        f"</form>{podskazka}"
        "<form action='/dobavit' method='post' style='background:#111827;border:1px solid #1e3a8a;padding:14px;border-radius:12px;margin-bottom:20px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;'>"
        f"<input type='hidden' name='pin' value='{pin}'>"
        "<select name='kategoriya' style='padding:9px;font-size:15px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;'>"
        "<option value='Игры'>🎮 Игры</option>"
        "<option value='Почта'>📧 Почта</option>"
        "<option value='Соцсети'>💬 Соцсети</option>"
        "<option value='Другое'>📁 Другое</option>"
        "</select>"
        "<input name='sait' placeholder='Игра или сайт' required style='padding:9px 12px;font-size:15px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;'>"
        "<input name='login' placeholder='Логин' required style='padding:9px 12px;font-size:15px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;'>"
        f"<input name='parol' value='{noviy_parol}' placeholder='Пароль' required style='padding:9px 12px;font-size:15px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;'>"
        "<input name='zametka' placeholder='Заметка (необязательно)' style='padding:9px 12px;font-size:15px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;flex:1;min-width:160px;'>"
        "<button type='submit' style='background:#7c3aed;color:#fff;font-weight:bold;font-size:15px;border:none;padding:9px 18px;border-radius:8px;cursor:pointer;'>Сохранить</button>"
        f"</form>{spisok_html}</body></html>"
    )

@app.post("/dobavit")
def dobavit(pin: str = Form(...), kategoriya: str = Form("Игры"), sait: str = Form(...), login: str = Form(...), parol: str = Form(...), zametka: str = Form("")):
    if pin == SECRET_PIN:
        kursor.execute("INSERT INTO akkaunty (sait, login, parol, izbrannoe, kategoriya, zametka) VALUES (?, ?, ?, 0, ?, ?)", (sait, login, parol, kategoriya, zametka))
        baza.commit()
    return RedirectResponse(f"/?pin={pin}", status_code=303)

@app.get("/fav/{id_zapisi}")
def fav(id_zapisi: int, pin: str = ""):
    if pin == SECRET_PIN:
        kursor.execute("UPDATE akkaunty SET izbrannoe = CASE WHEN COALESCE(izbrannoe, 0) = 1 THEN 0 ELSE 1 END WHERE rowid = ?", (id_zapisi,))
        baza.commit()
    return RedirectResponse(f"/?pin={pin}", status_code=303)

@app.post("/izmenit/{id_zapisi}")
def izmenit(id_zapisi: int, pin: str = Form(...), noviy: str = Form(...)):
    if pin == SECRET_PIN:
        kursor.execute("UPDATE akkaunty SET parol = ? WHERE rowid = ?", (noviy, id_zapisi))
        baza.commit()
    return RedirectResponse(f"/?pin={pin}", status_code=303)

@app.get("/udalit/{id_zapisi}")
def udalit(id_zapisi: int, pin: str = ""):
    if pin == SECRET_PIN:
        kursor.execute("DELETE FROM akkaunty WHERE rowid = ?", (id_zapisi,))
        baza.commit()
    return RedirectResponse(f"/?pin={pin}", status_code=303)

@app.get("/info")
def info():
    return {"avtor": "finq-2013", "versiya": 2}

@app.get("/statistika", response_class=HTMLResponse)
def statistika(pin: str = ""):
    if pin != SECRET_PIN:
        return "<h2 style='color:red;'>Доступ запрещён! Неверный PIN</h2>"
    kursor.execute("SELECT * FROM akkaunty")
    return f"<h2>Всего записей в базе: {len(kursor.fetchall())}</h2>"

if __name__ == "__main__":
    uvicorn.run("server:app", reload=True)
