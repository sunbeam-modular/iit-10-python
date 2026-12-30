from fastapi import FastAPI
from fastapi import Request
from pydantic import BaseModel
from database import get_connection
from dotenv import load_dotenv
import os
from utils import success, error
import uvicorn

load_dotenv()
app = FastAPI()

class User(BaseModel):
    name: str
    email: str 
    role: str

@app.middleware("http")
async def database_middleware(request: Request, call_next):
    db = get_connection()
    print("Database connected")
    request.state.db = db
    try:
        response = await call_next(request)
        return response
    finally:
        db.close()
        print("Database connection returned to pool")
        

@app.get("/users")
def get_users(request: Request):
    db = request.state.db

    with db.cursor() as cursor:
        sql = "select id, name, email, role from users"
        cursor.execute(sql)
        users = cursor.fetchall()

        if users:
            return success(users)
        else:
            return error("User not found")

@app.post("/users")
def add_user(user: User, request: Request):
    db = request.state.db

    with db.cursor() as cursor:
        sql = "Insert into users (name,email,role) values (%s,%s,%s)"
        values = (user.name, user.email, user.role)
        cursor.execute(sql,values)
        db.commit()

        if cursor.rowcount == 1:
            return ("User created successfully.")
        else:
            return error("User not created")

@app.put("/users/{id}")
def update_user(id: int, request: Request, user: User):
    db = request.state.db

    with db.cursor() as cursor:
        sql = "Update users SET name = %s, email = %s, role = %s where id = %s"
        values = (user.name, user.email, user.role, id)
        cursor.execute(sql,values)
        db.commit()

        if cursor.rowcount == 1:
            return ("User updated successfully.")
        else:
            return error("User not updated")

@app.delete("/users/{id}")
def delete_user(id: int, user: User, request: Request):
    db = request.state.db

    with db.cursor() as cursor:
        sql = "Delete from users where id = %s"

        cursor.execute(sql, (id,))

        db.commit()

        if cursor.rowcount == 1:
            return ("User deleted successfully.")
        else:
            return error("User not deleted")





@app.get("/users/{id}")
def get_user(id: int, request: Request):
    db = request.state.db

    with db.cursor() as cursor:
        sql = "select id, name, email, role from users where id = %s"
        cursor.execute(sql,(id,))
        user = cursor.fetchone()

        if user:
            return success(user)
        else:
            return error("User not found")

if __name__ == "__main__":
    uvicorn.run("demo1:app", 
    port=int(os.getenv("PORT", 5000)), 
    reload=True)