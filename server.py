import os
import random
import sqlite3
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse

load_dotenv()
SECRET_PIN = os.getenv("ADMIN_PIN", "2013")

app = FastAPI()

baza = sqlite3.connect("passwords.db", check_same_thread=False)
kursor = baza.cursor()
kursor.execute("CREATE TABLE IF NOT EXISTS akkaunty (sait TEXT, login TEXT, parol TEXT)")
baza.commit()

@app.get("/", response_class=HTMLResponse)
def glavnaya(pin: str = "", poisk: str = "", gen: int = 0):
    if pin != SECRET_PIN:
        oshibka = "<p style='color:#ff6b8b; font-weight:bold;'>Неверный PIN-код!</p>" if pin != "" else ""
        return f"""
        <html>
        <body style="background:#181825; color:#ffffff; font-family:Arial; font-size:18px; padding:50px; text-align:center;">
            <h2 style="color:#a6e3a1; font-size:28px;">Хранилище паролей 2.0 🔒</h2>
            <p>Введи мастер-PIN, чтобы открыть доступ:</p>
            <form action="/" method="get">
                <input type="password" name="pin" placeholder="PIN-код" required style="padding:10px; font-size:18px; border-radius:6px; border:none;">
                <button type="submit" style="background:#a6e3a1; color:#11111b; font-weight:bold; font-size:18px; border:none; padding:10px 20px; border-radius:6px; cursor:pointer;">Войти</button>
            </form>
            {oshibka}
        </body>
        </html>
        """

    kursor.execute("SELECT rowid, * FROM akkaunty WHERE sait LIKE ?", (f"%{poisk}%",))
    dannye = kursor.fetchall()

    kursor.execute("SELECT parol FROM akkaunty")
    vse_paroli = [p[0] for p in kursor.fetchall()]

    noviy_parol = "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$", k=12)) if gen == 1 else ""
    podskazka = f"<p style='color:#a6e3a1; font-size:19px;'>Сгенерированный пароль: <b>{noviy_parol}</b></p>" if noviy_parol else ""

    spisok_html = ""
    for stroka in dannye:
        sila = "<span style='color:#a6e3a1;'>[Надёжный]</span>" if len(stroka[3]) >= 10 else "<span style='color:#fab387;'>[Короткий]</span>"
        povtor = "<span style='color:#ff6b8b; font-weight:bold; margin-left:6px;'>[⚠️ Повтор!]</span>" if vse_paroli.count(stroka[3]) > 1 else ""
        spisok_html += f"""
        <div style="background:#45475a; color:#ffffff; font-size:18px; padding:14px; margin:10px 0; border-radius:8px;">
            <b style="color:#f9e2af;">{stroka[1]}</b> | Логин: <b>{stroka[2]}</b> | Пароль:
            <input type="password" id="p_{stroka[0]}" value="{stroka[3]}" readonly style="background:#313244; border:none; border-radius:4px; padding:4px 8px; color:#ffffff; font-size:18px; width:140px;">
            {sila}{povtor}
            <button type="button" onclick="let x=document.getElementById('p_{stroka[0]}'); x.type=(x.type==='password'?'text':'password');" style="background:#f9e2af; color:#11111b; font-weight:bold; font-size:16px; border:none; padding:6px 10px; border-radius:5px; cursor:pointer; margin-left:6px;">👁</button>
            <button type="button" onclick="navigator.clipboard.writeText('{stroka[3]}'); this.innerText='✓ Готово!'; setTimeout(()=>this.innerText='Копировать', 1500);" style="background:#89b4fa; color:#11111b; font-weight:bold; font-size:16px; border:none; padding:6px 12px; border-radius:5px; cursor:pointer; margin-left:6px;">Копировать</button>
            <form action="/izmenit/{stroka[0]}" method="post" style="display:inline; margin-left:10px;">
                <input type="hidden" name="pin" value="{pin}">
                <input name="noviy" placeholder="Новый пароль" required style="padding:5px; font-size:15px; border-radius:4px; border:none; width:130px;">
                <button type="submit" style="background:#cba6f7; color:#11111b; font-weight:bold; font-size:15px; border:none; padding:6px 10px; border-radius:5px; cursor:pointer;">Обновить</button>
            </form>
            <a href="/udalit/{stroka[0]}?pin={pin}" style="color:#ff87a2; font-weight:bold; margin-left:15px; text-decoration:none;">Удалить</a>
        </div>
        """

    return f"""
    <html>
    <body style="background:#181825; color:#ffffff; font-family:Arial; font-size:18px; padding:30px;">
        <h2 style="color:#a6e3a1; font-size:26px;">Хранилище паролей 2.0 (Записей: {len(dannye)}) <a href="/" style="font-size:16px; color:#ff87a2; margin-left:15px;">🔒 Заблокировать</a></h2>
        <form action="/" method="get" style="margin-bottom:18px;">
            <input type="hidden" name="pin" value="{pin}">
            <input name="poisk" value="{poisk}" placeholder="Поиск игры..." style="padding:8px; font-size:16px; border-radius:5px; border:none;">
            <button type="submit" style="background:#89b4fa; color:#11111b; font-weight:bold; font-size:16px; border:none; padding:8px 14px; border-radius:5px; cursor:pointer;">Найти</button>
            <a href="/?pin={pin}" style="color:#94e2d5; font-weight:bold; margin-left:12px;">Сбросить</a>
            <a href="/?pin={pin}&gen=1" style="color:#a6e3a1; font-weight:bold; margin-left:16px;">Сгенерировать пароль</a>
        </form>
        {podskazka}
        <form action="/dobavit" method="post" style="margin-bottom:22px;">
            <input type="hidden" name="pin" value="{pin}">
            <input name="sait" placeholder="Игра или сайт" required style="padding:8px; font-size:16px; border-radius:5px; border:none;">
            <input name="login" placeholder="Логин" required style="padding:8px; font-size:16px; border-radius:5px; border:none;">
            <input name="parol" value="{noviy_parol}" placeholder="Пароль" required style="padding:8px; font-size:16px; border-radius:5px; border:none;">
            <button type="submit" style="background:#a6e3a1; color:#11111b; font-weight:bold; font-size:16px; border:none; padding:8px 16px; border-radius:5px; cursor:pointer;">Сохранить</button>
        </form>
        {spisok_html}
    </body>
    </html>
    """

@app.post("/dobavit")
def dobavit(pin: str = Form(...), sait: str = Form(...), login: str = Form(...), parol: str = Form(...)):
    if pin == SECRET_PIN:
        kursor.execute("INSERT INTO akkaunty VALUES (?, ?, ?)", (sait, login, parol))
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
    dannye = kursor.fetchall()
    return f"<h2>Всего записей в базе: {len(dannye)}</h2>"

if __name__ == "__main__":
    uvicorn.run("server:app", reload=True)
