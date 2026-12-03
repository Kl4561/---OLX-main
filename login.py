import main
import sqlite3
import bcrypt
from fastapi import FastAPI, HTTPException 
from pydantic import BaseModel, Field

DB2 = "users.db" 
def get_connection_users():
    return sqlite3.connect(DB2)

class User(BaseModel): #Доделать ограничения. Пока что не используется
    login: str = Field(min_length=2, max_length=50, description="The login should be between 2 and 50 characters.")
    password : str = Field(min_length=2, max_length=20, description="The password should be between 2 and 20 characters.")

def endpoints(app: FastAPI) -> None:
    @app.get("/login")
    def login(login:str, password: str): #Использовать base model
        pwd_bytes = password.encode('utf-8')
        hashed = bcrypt.hashpw(pwd_bytes, bcrypt.gensalt()) #Здесь все неправильно, программа сверяется лишь с вводом пользователя. Добавить проверку хешированного пароля
        conn = get_connection_users()
        cur=conn.execute("SELECT login, password, role FROM users WHERE login = ? AND password = ?",(login, password)).fetchone()#Перейти на hashed...
        if cur == None:
            raise HTTPException(status_code=404, detail="Wrong login or password")
            
        x = conn.execute("SELECT id FROM users WHERE login = ?",(login,)).fetchone()
        main.userID = int(x[0])
        conn.close() 
        return {"message": "Logged in"}
        '''
        Для проверки верифицированного пароля
        
        password_byte_enc = plain_password.encode('utf-8')
        hashed_password = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_byte_enc, hashed_password)
        '''
        
    @app.post("/new account")
    def add_user(user:User):
        pwd_bytes = user.password.encode('utf-8')
        hashed = bcrypt.hashpw(pwd_bytes, bcrypt.gensalt())
        conn = get_connection_users()
        cur=conn.execute("INSERT INTO users (login, password, role) VALUES (?, ?, ?)", (user.login, hashed, "user",)) #Здесь уже используется хешированный пароль.
        conn.commit() #Из-за этого, прямо сейчас нельзя ввойти в новые созданные аккаунты, т.к программа ищет не хешированный пароль.
        x = conn.execute("SELECT (id) FROM users WHERE login = ? AND password = ?",(user.login, hashed)).fetchone()
        main.userID = int(x[0]) 
        new_id =cur.lastrowid
        conn.close() 
        return {"message": "Logged in"}

#Можно улучшить безопасность. Я бы использовал Cookie... или просто шифровать userID используя тот же bcrypt.