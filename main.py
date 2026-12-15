import app.login as login
import app.migration as migration
import app.comments as comments
import sqlite3
from fastapi import FastAPI, HTTPException 
from pydantic import BaseModel, Field
from pathlib import Path #Этот и следующий импорт не мой. Какого черта мой компилятор говорит со мной?
from fastapi.staticfiles import StaticFiles

app = FastAPI()

front_dir = Path(__file__).resolve().parent / "front"
app.mount("/app", StaticFiles(directory=front_dir, html=True), name="front")

#Вся папка front- вайбкод. Раздражает. Выбора нет.

userID = int(0)

DB = "databases/publications.db"
DB2 = "databases/users.db"
DB3 = "databases/comments.db"

def get_connection_publications():
    return sqlite3.connect(DB)

def get_connection_users():
    return sqlite3.connect(DB2)

def get_connection_comments():
    return sqlite3.connect(DB3)

class Publication(BaseModel): #Доделать ограничения.
    name: str = Field(min_length=2, max_length=100, description="The publication's name should be between 2 and 100 characters.")
    image: str
    description: str = Field(min_length=1, max_length=200, description="Description has a 200 character limit.")
    isAvailable: bool
    contact: str = Field(min_length=11, description="Number should be valid")

login.endpoints(app)
comments.endpoints(app)
migration.endpoints(app) #Удалить эту строку вместе с файлом migration на защите.

@app.get("/who am i") 
def check_ID():
    return {"message": userID} #Доделать личный кабинет

@app.get("/publications") 
def get_publications():
    conn = get_connection_publications()
    rows = conn.execute("SELECT id, poster, name, image, description, isAvailable, contact FROM publications",).fetchall()
    conn.close()
    if rows == None: 
        raise HTTPException(status_code=404, detail="Publications not found") 
    
    return [{"id": r[0], "poster": r[1], "name": r[2], "image": r[3], "description": r[4], "isAvailable": r[5], "contact": r[6]} for r in rows]

@app.get("/comment")
def get_comment(pub_id: int):
    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    users.close()
    if user == None: 
        raise HTTPException(status_code=404, detail="Log in first")
    if "banned" == user[0]:
        raise HTTPException(status_code=403, detail="You are banned")
    
    conn = get_connection_comments()
    cur=conn.execute("SELECT comment FROM comments WHERE pub_id = ?",(pub_id,)).fetchall()
    conn.close()
    if cur == None: 
        raise HTTPException(status_code=404, detail="Comments not found") 
    
    return [{"comment": c[0]} for c in cur]

@app.post("/publications") 
def add_publication(publication: Publication):
    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    users.close()
    if user == None: 
        raise HTTPException(status_code=404, detail="Log in first")
    if user[0] == "banned":
        raise HTTPException(status_code=403, detail="You are banned")

    conn = get_connection_publications() 
    cur=conn.execute("INSERT INTO publications (poster, name, image, description, isAvailable, contact) VALUES (?, ?, ?, ?, ?, ?)", (userID, publication.name, publication.image, publication.description, publication.isAvailable, publication.contact,)) 
    conn.commit() 
    new_id = cur.lastrowid
    conn.close() 
    return {"id": new_id}

@app.put("/publication/{id}")
def update_publication(pub_id: int, publication: Publication):
    pubs = get_connection_publications()
    pub=pubs.execute("SELECT poster FROM publications WHERE id = ?",(pub_id,)).fetchone()
    pubs.commit()
    pubs.close()

    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone() 
    users.close()

    if pub == None: 
        raise HTTPException(status_code=404, detail="Publication not found") 
    if user == None: 
        raise HTTPException(status_code=404, detail="Log in first")
    if user[0] == "banned":
        raise HTTPException(status_code=403, detail="You are banned")
    if userID != pub[0]:
        raise HTTPException(status_code=403, detail="You can only edit and delete your own publications.")
    
    conn = get_connection_publications() 
    cur=conn.execute("UPDATE publications SET name = ?, image = ?, description = ?, isAvailable = ?, contact = ? WHERE id = ?",(publication.name, publication.image, publication.description, publication.isAvailable, publication.contact, pub_id))
    conn.commit() 
    conn.close() 
    if cur.rowcount==0:
        raise HTTPException(status_code=404,detail="Publication not found") 
    
    return {"message": "updated"}



@app.delete("/publications/{id}")
def delete_publication(pub_id: int):
    pubs = get_connection_publications()
    pub=pubs.execute("SELECT poster FROM publications WHERE id = ?",(pub_id,)).fetchone()
    pubs.commit() 
    pubs.close()

    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    users.commit() 
    users.close()

    if pub == None: 
        raise HTTPException(status_code=404, detail="Publication not found") 
    if users == None: 
        raise HTTPException(status_code=403, detail="Log in first")
    if user[0] == "banned":
        raise HTTPException(status_code=403, detail="You are banned")
    if userID != pub[0]:
        raise HTTPException(status_code=403, detail="You can only edit and delete your own publications.") 
    
    conn = get_connection_publications() 
    cur=conn.execute("DELETE FROM publications WHERE id = ?",(pub_id,)) 
    conn.commit() 
    conn.close()
    if cur.rowcount == 0: 
        raise HTTPException(status_code=404, detail="Publication not found") 
    return {"message": "Publication deleted"}

@app.put("/buy/{id}") #Необходимо реализовать список покупок пользователя, может быть как отдельную таблицу
def buy_publication(pub_id: int):

    pubs = get_connection_publications()
    pub=pubs.execute("SELECT poster FROM publications WHERE id = ?",(pub_id,)).fetchone()
    pubs.close()

    pubs2 = get_connection_publications()
    pub2=pubs2.execute("SELECT isAvailable FROM publications WHERE id = ?",(pub_id,)).fetchone()
    pubs2.close()

    #Возможно, я могу запрашивать poster и isAvailable в одном запросе? Тогда userID нужно будет сверять с pubs[0], а наличие с pubs[1].
    #Реализовал в тестовом эндпоинте test, но пока не знаю как реализовать в этих проверках

    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    users.commit()
    users.close()

    if user == None: 
        raise HTTPException(status_code=403, detail="Log in first")
    if user[0] == "banned":
        raise HTTPException(status_code=403, detail="You are banned")
    if pub == None: 
        raise HTTPException(status_code=404, detail="Publication not found") 
    if userID == pub[0]:
        raise HTTPException(status_code=403, detail="Buying your own publication is forbidden")
    if pub2[0] == 0: #Не False а 0!!!
        raise HTTPException(status_code=403, detail="Publication unavailable")
    else:
        conn = get_connection_publications() 
        cur=conn.execute("UPDATE publications SET isAvailable = ? WHERE id = ?",(False, pub_id))
        conn.commit() 
        conn.close() 
        if cur == None:
            raise HTTPException(status_code=404,detail="Publication not found") 
    return {"message": "bought"}

'''
@app.get("/test")
def test(pub_id: int):
    conn = get_connection_publications()
    cur=conn.execute("SELECT poster, isAvailable FROM publications WHERE id = ?",(pub_id,)).fetchall()
    conn.close()
    if cur == None: 
        raise HTTPException(status_code=404, detail="Publications not found") 
    
    return [{"1": c[0], "2": c[1]} for c in cur]
'''

#АДМИН ЭНДПОИНТЫ
@app.put("/ban/{id}")
def adm_ban_user(user_id: int):
    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    users.close()

    if user == None: 
        raise HTTPException(status_code=403, detail="Log in first")
    if user[0] != "admin": 
        raise HTTPException(status_code=404, detail="You are not an admin")
    else:
        conn = get_connection_users() 
        cur=conn.execute("UPDATE users SET role = ? WHERE id = ?",("banned", user_id))
        conn.commit() 
        conn.close() 
        if cur.rowcount==0:
            raise HTTPException(status_code=404,detail="User not found") 
        return {"message": "banned"}

@app.delete("/publication/{id}")
def adm_publication_delete(pub_id: int):
    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    users.commit() 
    users.close()
    if user == None: 
        raise HTTPException(status_code=403, detail="Log in first")
    if user[0] != "admin": 
        raise HTTPException(status_code=404, detail="You are not an admin")
    else: 
        conn = get_connection_publications() 
        cur=conn.execute("DELETE FROM publications WHERE id = ?",(pub_id,)) 
        conn.commit() 
        conn.close()
        if cur.rowcount == 0: 
            raise HTTPException(status_code=404, detail="Publication not found") 
        return {"message": "Publication deleted"}

@app.put("/publications/{id}")
def adm_publication_update(pub_id: int, publication: Publication):
    users = get_connection_users()
    user=users.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    users.close()
    if user == None: 
        raise HTTPException(status_code=403, detail="Log in first")
    if user[0] != "admin":
        raise HTTPException(status_code=404, detail="You are not an admin")
    else: 
        conn = get_connection_publications() 
        cur=conn.execute("UPDATE publications SET name = ?, image = ?, description = ?, isAvailable = ?, contact = ? WHERE id = ?",(publication.name, publication.image, publication.description, publication.isAvailable, publication.contact, pub_id))
        conn.commit() 
        conn.close() 
        if cur.rowcount==0:
            raise HTTPException(status_code=404,detail="Publication not found") 
        return {"message": "updated"}