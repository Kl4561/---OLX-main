import main
import sqlite3
import bcrypt
from fastapi import FastAPI, HTTPException 
from pydantic import BaseModel, Field

DB3 = "databases/comments.db" 
def get_connection_comments():
    return sqlite3.connect(DB3)

class Comment(BaseModel): #Доделать ограничения.
    comment: str = Field(min_length=8, max_length=50, description="The comment should be between 8 and 50 characters.")

def endpoints(app: FastAPI) -> None:
    @app.post("/comment") 
    def add_comment(pub_id: int, comment: Comment):
        comm = get_connection_comments() 
        com=comm.execute("INSERT INTO comments (comment, pub_id) VALUES (?, ?)", (comment.comment, pub_id)) 
        comm.commit() 
        comm.close() 
        return {"message": "comment posted"}