from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
import sqlite3

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
def glavnaya():
    baza = sqlite3.connect("passwords.db")
    kursor = baza.cursor()
    kursor.execute("CREATE TABLE IF NOT EXISTS akkaunty (sait TEXT, login TEXT, parol TEXT)")
    kursor.execute("SELECT * FROM akkaunty")
    dannye = kursor.fetchall()
    baza.close()

    spisok_html = ""
    for stroka in dannye:
        spisok_html += f"<li><b>{stroka[0]}</b> | Логин: {stroka[1]} | Пароль: {stroka[2]}</li>"

    return f"""
    <html>
    <body style="background:#1e1e2e; color:#cdd6f4; font-family:Arial; padding:30px;">
        <h2>Сейф паролей by finq</h2>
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
import uvicorn

if __name__ == "__main__":
    uvicorn.run("server:app", reload=True)
