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
        err = "<p style='color:#ff6b8b;font-weight:bold;'>Неверный PIN-код!</p>" if pin != "" else ""
        return f"<html><body style='background:#181825;color:#fff;font-family:Arial;font-size:18px;padding:50px;text-align:center;'><h2 style='color:#a6e3a1;font-size:28px;'>Хранилище паролей 2.0 🔒</h2><p>Введи мастер-PIN:</p><form action='/' method='get'><input type='password' name='pin' placeholder='PIN-код' required style='padding:10px;font-size:18px;border-radius:6px;border:none;'><button type='submit' style='background:#a6e3a1;color:#111;font-weight:bold;font-size:18px;border:none;padding:10px 20px;border-radius:6px;cursor:pointer;'>Войти</button></form>{err}</body></html>"

    if kat:
        kursor.execute("SELECT rowid, sait, login, parol, COALESCE(izbrannoe,0), COALESCE(kategoriya,'Игры'), COALESCE(zametka,'') FROM akkaunty WHERE sait LIKE ? AND COALESCE(kategoriya,'Игры')=? ORDER BY COALESCE(izbrannoe,0) DESC, rowid DESC", (f"%{poisk}%", kat))
    else:
        kursor.execute("SELECT rowid, sait, login, parol, COALESCE(izbrannoe,0), COALESCE(kategoriya,'Игры'), COALESCE(zametka,'') FROM akkaunty WHERE sait LIKE ? ORDER BY COALESCE(izbrannoe,0) DESC, rowid DESC", (f"%{poisk}%",))
    dannye = kursor.fetchall()

    kursor.execute("SELECT parol FROM akkaunty")
    vse_paroli = [p[0] for p in kursor.fetchall()]
    noviy_parol = "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$", k=12)) if gen == 1 else ""
    podskazka = f"<p style='color:#a6e3a1;font-size:19px;'>Сгенерированный пароль: <b>{noviy_parol}</b></p>" if noviy_parol else ""

    spisok_html = ""
    for s in dannye:
        fav = s[4] == 1
        ramka = "border:2px solid #f9e2af;" if fav else "border:2px solid transparent;"
        zvezda = "⭐" if fav else "☆"
        sila = "<span style='color:#a6e3a1;'>[Надёжный]</span>" if len(s[3]) >= 10 else "<span style='color:#fab387;'>[Короткий]</span>"
        povtor = "<span style='color:#ff6b8b;font-weight:bold;margin-left:6px;'>[⚠️ Повтор!]</span>" if vse_paroli.count(s[3]) > 1 else ""
        zam = f"<div style='color:#bac2de;font-size:15px;margin-top:6px;'>📝 Заметка: {s[6]}</div>" if s[6] else ""
        spisok_html += f"<div style='background:#45475a;{ramka}color:#fff;font-size:18px;padding:14px;margin:10px 0;border-radius:8px;'><a href='/fav/{s[0]}?pin={pin}' style='text-decoration:none;font-size:22px;margin-right:8px;'>{zvezda}</a><span style='background:#313244;color:#94e2d5;padding:3px 8px;border-radius:5px;font-size:14px;margin-right:8px;'>{s[5]}</span><b style='color:#f9e2af;'>{s[1]}</b> | Логин: <b>{s[2]}</b> | Пароль: <input type='password' id='p_{s[0]}' value='{s[3]}' readonly style='background:#313244;border:none;border-radius:4px;padding:4px 8px;color:#fff;font-size:18px;width:140px;'> {sila}{povtor} <button type='button' onclick=\"let x=document.getElementById('p_{s[0]}');x.type=(x.type==='password'?'text':'password');\" style='background:#f9e2af;color:#111;font-weight:bold;font-size:16px;border:none;padding:6px 10px;border-radius:5px;cursor:pointer;margin-left:6px;'>👁</button><button type='button' onclick=\"navigator.clipboard.writeText('{s[3]}');this.innerText='✓ Готово!';setTimeout(()=>this.innerText='Копировать',1500);\" style='background:#89b4fa;color:#111;font-weight:bold;font-size:16px;border:none;padding:6px 12px;border-radius:5px;cursor:pointer;margin-left:6px;'>Копировать</button><form action='/izmenit/{s[0]}' method='post' style='display:inline;margin-left:10px;'><input type='hidden' name='pin' value='{pin}'><input name='noviy' placeholder='Новый пароль' required style='padding:5px;font-size:15px;border-radius:4px;border:none;width:130px;'><button type='submit' style='background:#cba6f7;color:#111;font-weight:bold;font-size:15px;border:none;padding:6px 10px;border-radius:5px;cursor:pointer;'>Обновить</button></form><a href='/udalit/{s[0]}?pin={pin}' style='color:#ff87a2;font-weight:bold;margin-left:15px;text-decoration:none;'>Удалить</a>{zam}</div>"

    return f"<html><body style='background:#181825;color:#fff;font-family:Arial;font-size:18px;padding:30px;'><h2 style='color:#a6e3a1;font-size:26px;'>Хранилище паролей 2.0 (Записей: {len(dannye)}) <a href='/' style='font-size:16px;color:#ff87a2;margin-left:15px;'>🔒 Заблокировать</a></h2><div style='margin-bottom:15px;'>Фильтр: <a href='/?pin={pin}' style='color:#fff;background:#313244;padding:5px 10px;border-radius:5px;text-decoration:none;margin-left:6px;'>Все</a><a href='/?pin={pin}&kat=Игры' style='color:#94e2d5;background:#313244;padding:5px 10px;border-radius:5px;text-decoration:none;margin-left:6px;'>🎮 Игры</a><a href='/?pin={pin}&kat=Почта' style='color:#f9e2af;background:#313244;padding:5px 10px;border-radius:5px;text-decoration:none;margin-left:6px;'>📧 Почта</a><a href='/?pin={pin}&kat=Соцсети' style='color:#cba6f7;background:#313244;padding:5px 10px;border-radius:5px;text-decoration:none;margin-left:6px;'>💬 Соцсети</a><a href='/?pin={pin}&kat=Другое' style='color:#fab387;background:#313244;padding:5px 10px;border-radius:5px;text-decoration:none;margin-left:6px;'>📁 Другое</a></div><form action='/' method='get' style='margin-bottom:18px;'><input type='hidden' name='pin' value='{pin}'><input name='poisk' value='{poisk}' placeholder='Поиск игры...' style='padding:8px;font-size:16px;border-radius:5px;border:none;'><button type='submit' style='background:#89b4fa;color:#111;font-weight:bold;font-size:16px;border:none;padding:8px 14px;border-radius:5px;cursor:pointer;'>Найти</button><a href='/?pin={pin}' style='color:#94e2d5;font-weight:bold;margin-left:12px;'>Сбросить</a><a href='/?pin={pin}&gen=1' style='color:#a6e3a1;font-weight:bold;margin-left:16px;'>Сгенерировать пароль</a></form>{podskazka}<form action='/dobavit' method='post' style='margin-bottom:22px;'><input type='hidden' name='pin' value='{pin}'><select name='kategoriya' style='padding:8px;font-size:16px;border-radius:5px;border:none;'><option value='Игры'>🎮 Игры</option><option value='Почта'>📧 Почта</option><option value='Соцсети'>💬 Соцсети</option><option value='Другое'>📁 Другое</option></select><input name='sait' placeholder='Игра или сайт' required style='padding:8px;font-size:16px;border-radius:5px;border:none;'><input name='login' placeholder='Логин' required style='padding:8px;font-size:16px;border-radius:5px;border:none;'><input name='parol' value='{noviy_parol}' placeholder='Пароль' required style='padding:8px;font-size:16px;border-radius:5px;border:none;'><input name='zametka' placeholder='Заметка (необязательно)' style='padding:8px;font-size:16px;border-radius:5px;border:none;'><button type='submit' style='background:#a6e3a1;color:#111;font-weight:bold;font-size:16px;border:none;padding:8px 16px;border-radius:5px;cursor:pointer;'>Сохранить</button></form>{spisok_html}</body></html>"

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
