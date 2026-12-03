import login
import migration
import sqlite3
from fastapi import FastAPI, HTTPException 
from pydantic import BaseModel, Field
app = FastAPI()

userID = int(0)

DB = "publications.db"
DB2 = "users.db"

def get_connection_publications():
    return sqlite3.connect(DB)
def get_connection_users():
    return sqlite3.connect(DB2)

class Publication(BaseModel): #Доделать ограничения.
    name: str = Field(min_length=2, max_length=100, description="The publication's name should be between 2 and 100 characters.")
    image: str
    description: str = Field(min_length=1, max_length=200, description="Description has a 200 character limit.")
    isAvailable: bool
    contact: str = Field(min_length=11, description="Number should be valid")

login.endpoints(app)
migration.endpoints(app) #Удалить вместе с файлом migration на защите.

@app.get("/who am i") 
def checkID():
    return {"message": userID} #Доделать личный кабинет


@app.get("/publications") 
def get_publications():
    conn = get_connection_publications()
    rows = conn.execute("SELECT id, poster, name, image, description, isAvailable, contact FROM publications",).fetchall()
    conn.close()
    if rows == None: 
        raise HTTPException(status_code=404, detail="Publications not found") 
    
    return [{"id": r[0], "poster": r[1], "name": r[2], "image": r[3], "description": r[4], "isAvailable": r[5], "contact": r[6]} for r in rows]

@app.post("/publications") 
def add_publication(publication: Publication):
    conn = get_connection_publications() 
    cur=conn.execute("INSERT INTO publications (poster, name, image, description, isAvailable, contact) VALUES (?, ?, ?, ?, ?, ?)", (userID, publication.name, publication.image, publication.description, publication.isAvailable, publication.contact,)) 
    conn.commit() 
    new_id =cur.lastrowid
    conn.close() 
    return {"id": new_id}

@app.put("/publications/{id}")
def update_publication(pub_id: int, publication: Publication):
    verif = get_connection_publications() #Возможно, стоит переименовать
    ver=verif.execute("SELECT poster FROM publications WHERE id = ?",(pub_id,)).fetchone()
    verif.commit()
    verif.close()

    admverif = get_connection_users() #Возможно, стоит переименовать
    admver=admverif.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    admverif.commit() 
    admverif.close()

    if ver == None: 
        raise HTTPException(status_code=404, detail="Publication not found") 

    if admver == None: 
        raise HTTPException(status_code=404, detail="Log in first") 

    if "admin" == admver[0] or userID == ver[0]:
        conn = get_connection_publications() 
        cur=conn.execute("UPDATE publications SET name = ?, image = ?, description = ?, isAvailable = ?, contact = ? WHERE id = ?",(publication.name, publication.image, publication.description, publication.isAvailable, publication.contact, pub_id))
        conn.commit() 
        conn.close() 
        if cur.rowcount==0:
            raise HTTPException(status_code=404,detail="Publication not found") 
        return {"message": "updated"}

    else:
        raise HTTPException(status_code=403, detail="You can only edit and delete your own publications.")

@app.delete("/publications/{id}") #Я поражен, но этот эндпоинт работает так, как я задумывал!
def delete_publication(pub_id: int):
    verif = get_connection_publications() #Возможно, стоит переименовать
    ver=verif.execute("SELECT poster FROM publications WHERE id = ?",(pub_id,)).fetchone()
    verif.commit() 
    verif.close()

    admverif = get_connection_users() #Возможно, стоит переименовать
    admver=admverif.execute("SELECT role FROM users WHERE id = ?",(userID,)).fetchone()
    admverif.commit() 
    admverif.close()

    if ver == None: 
        raise HTTPException(status_code=404, detail="Publication not found") 

    if admver == None: 
        raise HTTPException(status_code=403, detail="Log in first") 

    if "admin" == admver[0] or userID == ver[0]: 
        conn = get_connection_publications() 
        cur=conn.execute("DELETE FROM publications WHERE id = ?",(pub_id,)) 
        conn.commit() 
        conn.close()
        if cur.rowcount == 0: 
            raise HTTPException(status_code=404, detail="Publication not found") 
        return {"message": "Publication deleted"}

    else:
        raise HTTPException(status_code=403, detail="You can only edit and delete your own publications.")

@app.put("/buy/{id}") #Необходимо реализовать список покупок пользователя, может быть как отдельную таблицу
def buy_publication(pub_id: int):

    verif = get_connection_publications()
    ver=verif.execute("SELECT poster FROM publications WHERE id = ?",(pub_id,)).fetchone()
    verif.close()

    available = get_connection_publications()
    av=available.execute("SELECT isAvailable FROM publications WHERE id = ?",(pub_id,)).fetchone() #Возможно, я могу запрашивать poster и isAvailable в одном запросе?
    available.close() #Тогда userID нужно будет сверять с ver[0], а наличие с ver[1]. Названия так же громоздкие, возможно, стоит переименовать

    idverif = get_connection_users()
    idver=idverif.execute("SELECT id FROM users WHERE id = ?",(userID,)).fetchone()
    idverif.commit() 
    idverif.close()

    if ver == None: 
        raise HTTPException(status_code=404, detail="Publication not found") 
    if userID == ver[0]:
        raise HTTPException(status_code=403, detail="Buying your own publication is forbidden")
    if 0 == av[0]: #Не False а 0!!!
        raise HTTPException(status_code=403, detail="Publication unavailable")
    if idver == None: 
        raise HTTPException(status_code=403, detail="Log in first")
    else:
        conn = get_connection_publications() 
        cur=conn.execute("UPDATE publications SET isAvailable = ? WHERE id = ?",(False, pub_id))
        conn.commit() 
        conn.close() 
        if cur == None:
            raise HTTPException(status_code=404,detail="Publication not found") 
    return {"message": "bought"}

#Возможно, main слишком громоздкий, добавить больше файлов?
#Сделать комментарии, пока что без малейшего понятия как, скорее всего создать третью DB с foreign key