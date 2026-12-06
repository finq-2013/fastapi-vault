from fastapi import FastAPI
import sqlite3

app = FastAPI()

@app.get("/")
def glavnaya():
    return {"soobshenie": "Привет, finq-2013! Перейди на /paroli чтобы увидеть сейф"}

@app.get("/paroli")
def pokazat_paroli():
    baza = sqlite3.connect("passwords.db")
    kursor = baza.cursor()
    kursor.execute("SELECT * FROM akkaunty")
    dannye = kursor.fetchall()
    baza.close()
    return {"moi_akkaunty": dannye}
