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
def glavnaya(poisk: str = "", gen: int = 0):
    kursor.execute("SELECT rowid, * FROM akkaunty WHERE sait LIKE ?", (f"%{poisk}%",))
    dannye = kursor.fetchall()

    noviy_parol = "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$", k=12)) if gen == 1 else ""
    podskazka = f"<p style='color:#a6e3a1;'>Сгенерированный пароль: <b>{noviy_parol}</b></p>" if noviy_parol else ""

    spisok_html = ""
    for stroka in dannye:
        spisok_html += f"""
        <div style="background:#313244; padding:10px; margin:8px 0; border-radius:8px;">
            <b>{stroka[1]}</b> | Логин: {stroka[2]} | Пароль: {stroka[3]}
            <button type="button" onclick="navigator.clipboard.writeText('{stroka[3]}')" style="background:#89b4fa; border:none; padding:4px 8px; cursor:pointer; margin-left:10px;">Копировать</button>
            <a href="/udalit/{stroka[0]}" style="color:#f38ba8; margin-left:15px;">Удалить</a>
        </div>
        """

    return f"""
    <html>
    <body style="background:#1e1e2e; color:#cdd6f4; font-family:Arial; padding:30px;">
        <h2 style="color:#a6e3a1;">Хранилище паролей 2.0 (Записей: {len(dannye)})</h2>
        <form action="/" method="get" style="margin-bottom:15px;">
            <input name="poisk" value="{poisk}" placeholder="Поиск игры...">
            <button type="submit" style="background:#89b4fa; border:none; padding:5px 10px; cursor:pointer;">Найти</button>
            <a href="/" style="color:#89b4fa; margin-left:8px;">Сбросить</a>
            <a href="/?gen=1" style="color:#a6e3a1; margin-left:15px;">Сгенерировать пароль</a>
        </form>
        {podskazka}
        <form action="/dobavit" method="post" style="margin-bottom:20px;">
            <input name="sait" placeholder="Игра или сайт" required>
            <input name="login" placeholder="Логин" required>
            <input name="parol" value="{noviy_parol}" placeholder="Пароль" required>
            <button type="submit" style="background:#a6e3a1; border:none; padding:5px 12px; cursor:pointer;">Сохранить</button>
        </form>
        {spisok_html}
    </body>
    </html>
    """

@app.post("/dobavit")
def dobavit(sait: str = Form(...), login: str = Form(...), parol: str = Form(...)):
    kursor.execute("INSERT INTO akkaunty VALUES (?, ?, ?)", (sait, login, parol))
    baza.commit()
    return RedirectResponse("/", status_code=303)

@app.get("/udalit/{id_zapisi}")
def udalit(id_zapisi: int):
    kursor.execute("DELETE FROM akkaunty WHERE rowid = ?", (id_zapisi,))
    baza.commit()
    return RedirectResponse("/", status_code=303)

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
