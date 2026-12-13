from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
import sqlite3
import os
from dotenv import load_dotenv
import uvicorn
load_dotenv()
app = FastAPI()

@app.get("/", response_class=HTMLResponse)
def glavnaya(poisk: str = ""):
    baza = sqlite3.connect("passwords.db")
    kursor = baza.cursor()
    kursor.execute("CREATE TABLE IF NOT EXISTS akkaunty (sait TEXT, login TEXT, parol TEXT)")
    kursor.execute("SELECT rowid, * FROM akkaunty WHERE sait LIKE ?", (f"%{poisk}%",))
    dannye = kursor.fetchall()
    baza.close()

    spisok_html = ""
    for stroka in dannye:
        spisok_html += f"""
        <li style="margin:8px 0;">
            <b>{stroka[1]}</b> | Логин: {stroka[2]} | Пароль: {stroka[3]}
            <button type="button" onclick="navigator.clipboard.writeText('{stroka[3]}')" style="background:#89b4fa; border:none; padding:2px 8px; cursor:pointer; margin-left:10px;">Скопировать</button>
            <form action="/udalit" method="post" style="display:inline; margin-left:6px;">
                <input type="hidden" name="nomer" value="{stroka[0]}">
                <button type="submit" style="background:#fab387; border:none; padding:2px 8px; cursor:pointer;">Убрать</button>
            </form>
        </li>
        """

    return f"""
    <html>
    <body style="background:#1e1e2e; color:#cdd6f4; font-family:Arial; padding:30px;">
    <h2 style="color:#a6e3a1;">Хранилище паролей 2.0 (Записей: {len(dannye)})</h2>
        <form action="/" method="get" style="margin-bottom:15px;"><input name="poisk" placeholder="Поиск игры..."><button type="submit">Найти</button> <a href="/" style="color:#89b4fa; margin-left:8px;">Сбросить</a></form>
        <form action="/dobavit" method="post">
            <input name="sait" placeholder="Сайт / Игра" required>
            <input name="login" placeholder="Логин" required>
            <input name="parol" placeholder="Пароль" required>
            <button type="submit" style="background:#a6e3a1; border:none; padding:6px 12px; cursor:pointer;">Сохранить</button>
        </form>
        <hr style="border-color:#313244; margin:20px 0;">
        <ul>{spisok_html}</ul>
    </body>
    </html>
    """

@app.post("/dobavit")
def dobavit_parol(sait: str = Form(...), login: str = Form(...), parol: str = Form(...)):
    baza = sqlite3.connect("passwords.db")
    kursor = baza.cursor()
    kursor.execute("INSERT INTO akkaunty VALUES (?, ?, ?)", (sait, login, parol))
    baza.commit()
    baza.close()
    return RedirectResponse("/", status_code=303)

@app.post("/udalit")
def udalit_parol(nomer: int = Form(...)):
    baza = sqlite3.connect("passwords.db")
    kursor = baza.cursor()
    kursor.execute("DELETE FROM akkaunty WHERE rowid = ?", (nomer,))
    baza.commit()
    baza.close()
    return RedirectResponse("/", status_code=303)

@app.get("/info")
def info():
    return {"avtor": "finq-2013", "versiya": 2}

@app.get("/statistika")
def statistika(pin: str = ""):
    if pin != os.getenv("ADMIN_PIN"):
        return {"oshibka": "Неверный ПИН-код!"}
    baza = sqlite3.connect("passwords.db")
    kursor = baza.cursor()
    kursor.execute("CREATE TABLE IF NOT EXISTS akkaunty (sait TEXT, login TEXT, parol TEXT)")
    kursor.execute("SELECT rowid, * FROM akkaunty")
    dannye = kursor.fetchall()
    baza.close()
    return {"vsego_parolei": len(dannye)}

if __name__ == "__main__":

    uvicorn.run("server:app", reload=True)
.
