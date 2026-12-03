#Этот файл используется для создания таблиц в проекте, на финальной защите удалить!

import sqlite3
import bcrypt
from fastapi import FastAPI, HTTPException 

def create_tables():
    conn = get_connection_publications()
    conn.execute("""CREATE TABLE IF NOT EXISTS publications ( id INTEGER PRIMARY KEY AUTOINCREMENT, poster INT, name TEXT, image TEXT, description TEXT, isAvailable BOOL, contact TEXT)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS users ( id INTEGER PRIMARY KEY AUTOINCREMENT, login TEXT, password TEXT, role TEXT)""")
    conn.commit()
    conn.close()

create_tables()

DB = "publications.db"
DB2 = "users.db"

def get_connection_publications():
    return sqlite3.connect(DB)
 
def get_connection_users():
    return sqlite3.connect(DB2)

def create_publications():
    conn = get_connection_publications()
    conn.executemany(
        "INSERT INTO publications(poster, name, image, description, isAvailable, contact) VALUES(?, ?, ?, ?, ?, ?)",
        [(2, "Bike", "Bike.png", "Cool bike", True, "89876543212"),
        (2, "Phone", "Phone.png", "Used phone", True, "89876543212"),
        (3, "Laptop", "Laptop.png", "Used laptop", True, "89876543212"),
        (4, "Illicit materials", "Contrafact.png", "Illicit description", False, "89876543212"),
        (5, "Default", "Default.png", "Some random thing", True, "89876543212")]) 
    conn.commit()
    conn.close()

#Сделать больше публикаций. Пусть будет 10-15 уникальных публикаций

'''
#С хешем
def create_users():
    conn = get_connection_users()
    conn.executemany(
        "INSERT INTO users(login, password, role) VALUES(?, ?, ?)",
        [("super@gmail.com", bcrypt.hashpw("88005553535".encode('utf-8'), bcrypt.gensalt()), "admin"),
        ("vasya@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("oleg@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("agressor@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("aleksei@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user")]) 
    conn.commit()
    conn.close()
'''

#Как только в login.py будет работать проверка хешированного пароля, использвать insert с хешированными паролями.
#Больше пользователей. Пусть будет 10 пользователей

#Без хеширования, временно, удалить как только доделаю проверку в login
def create_users():
    conn = get_connection_users()
    conn.executemany(
        "INSERT INTO users(login, password, role) VALUES(?, ?, ?)",
        [("super@gmail.com", "88005553535", "admin"),
        ("vasya@gmail.com", "123", "user"),
        ("oleg@gmail.com", "123", "user"),
        ("agressor@gmail.com", "123", "user"),
        ("aleksei@gmail.com", "123", "user")]) 
    conn.commit()
    conn.close()

def endpoints(app: FastAPI) -> None:
    @app.get("/migrations")
    def migrate():
        create_publications()
        create_users()
        return {"message": "Migrated"}
