#Этот файл используется для создания таблиц в проекте, на финальной защите удалить!

import sqlite3
import bcrypt
from fastapi import FastAPI, HTTPException

DB = "databases/publications.db"
DB2 = "databases/users.db"
DB3 = "databases/comments.db"

def get_connection_publications():
    return sqlite3.connect(DB)
 
def get_connection_users():
    return sqlite3.connect(DB2)

def get_connection_comments():
    return sqlite3.connect(DB3)

def create_table():
    conn = get_connection_users()
    conn.execute("""CREATE TABLE IF NOT EXISTS users ( id INTEGER PRIMARY KEY AUTOINCREMENT, login TEXT, password TEXT, role TEXT)""")
    conn.commit()
    conn.close()

def create_table2():
    conn = get_connection_publications()
    conn.execute("""CREATE TABLE IF NOT EXISTS publications ( id INTEGER PRIMARY KEY AUTOINCREMENT, poster INT, name TEXT, image TEXT, description TEXT, isAvailable BOOL, contact TEXT)""")
    conn.commit()
    conn.close()

def create_table3():
    conn = get_connection_comments()
    conn.execute("""CREATE TABLE IF NOT EXISTS comments ( id INTEGER PRIMARY KEY AUTOINCREMENT, comment TEXT, pub_id INT)""")
    conn.commit()
    conn.close()

def create_publications():
    conn = get_connection_publications()
    conn.executemany(
        "INSERT INTO publications(poster, name, image, description, isAvailable, contact) VALUES(?, ?, ?, ?, ?, ?)",
        [(2, "Bike", "Bike.png", "Cool bike", True, "89876543212"),
        (2, "Phone", "Phone.png", "Used phone", True, "89876543212"),
        (3, "Laptop", "Laptop.png", "Used laptop", True, "89876543212"),
        (4, "Illicit materials", "Contrafact.png", "Illicit description", False, "89876543212"),
        (5, "Books", "Books.png", "Educational books", True, "89876543212"),
        (5, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (6, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (6, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (7, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (7, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (8, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (8, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (9, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (9, "Default", "Default.png", "Some random thing", True, "89876543212"),
        (10, "Default", "Default.png", "Some random thing", True, "89876543212")]) 
    conn.commit()
    conn.close()

#Заменить эти заглушки на какие то публикации.


def create_users():
    conn = get_connection_users()
    conn.executemany(
        "INSERT INTO users(login, password, role) VALUES(?, ?, ?)",
        [("super@gmail.com", bcrypt.hashpw("88005553535".encode('utf-8'), bcrypt.gensalt()), "admin"),
        ("vasya@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("oleg@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("agressor@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("aleksei@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("?@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("?@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("?@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("?@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user"),
        ("?@gmail.com", bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt()), "user")]) 
    conn.commit()
    conn.close()
#Заменить эти заглушки на какие то логины.

def endpoints(app: FastAPI) -> None:
    @app.get("/migrations")
    def migrate():
        create_table()
        create_table2()
        create_table3()
        create_publications()
        create_users()
        return {"message": "Migrated"}