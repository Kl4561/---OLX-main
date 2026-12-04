import main
import sqlite3
import bcrypt
from fastapi import FastAPI, HTTPException 
from pydantic import BaseModel, Field

DB2 = "users.db" 
def get_connection_users():
    return sqlite3.connect(DB2)

class User(BaseModel): #Доделать ограничения.
    login: str = Field(min_length=2, max_length=50, description="The login should be between 2 and 50 characters.")
    password : str = Field(min_length=2, max_length=20, description="The password should be between 2 and 20 characters.")

def endpoints(app: FastAPI) -> None:
    @app.get("/login")
    def login(login:str, password: str): #Использовать base model
        conn = get_connection_users()
        cur=conn.execute("SELECT password FROM users WHERE login = ?",(login,)).fetchone()

        pwd_bytes = password.encode('utf-8')
        if cur == None:
            raise HTTPException(status_code=404, detail="Wrong login or password")
        hashed = cur[0]

        if cur == None or bcrypt.checkpw(pwd_bytes, hashed) == 0:
            raise HTTPException(status_code=404, detail="Wrong login or password")
            
        x = conn.execute("SELECT id FROM users WHERE login = ?",(login,)).fetchone()
        main.userID = int(x[0])
        conn.close() 
        return {"message": "Logged in"}
        
    @app.post("/new account")
    def add_user(user:User):
        pwd_bytes = user.password.encode('utf-8')
        hashed = bcrypt.hashpw(pwd_bytes, bcrypt.gensalt())
        conn = get_connection_users()
        cur=conn.execute("INSERT INTO users (login, password, role) VALUES (?, ?, ?)", (user.login, hashed, "user",))
        conn.commit()
        x = conn.execute("SELECT (id) FROM users WHERE login = ? AND password = ?",(user.login, hashed)).fetchone()
        main.userID = int(x[0]) 
        new_id =cur.lastrowid
        conn.close() 
        return {"message": "Logged in"}

#Можно улучшить безопасность. Я бы использовал Cookie... или просто шифровать userID используя тот же bcrypt.