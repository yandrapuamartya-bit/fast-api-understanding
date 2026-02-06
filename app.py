from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import sqlite3

import db  # <-- your db.py

app = FastAPI(title="FastAPI + SQLite (3-file setup)")

# Ensure DB exists + seeded
@app.on_event("startup")
def startup():
    db.init_db_and_seed()

# -----------------------------
# Models
# -----------------------------
class UserCreate(BaseModel):
    name: str
    email: str
    age: int

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    age: int

# -----------------------------
# Serve client.html
# -----------------------------
@app.get("/", response_class=HTMLResponse)
def serve_client():
    with open("client.html", "r", encoding="utf-8") as f:
        return f.read()

# -----------------------------
# API Endpoints
# -----------------------------
@app.get("/api/users", response_model=List[UserOut])
def list_users():
    return db.list_users()

@app.get("/api/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    user = db.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post("/api/users", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate):
    try:
        return db.create_user(payload.name, payload.email, payload.age)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Email already exists")

@app.put("/api/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, payload: UserUpdate):
    try:
        updated = db.update_user(user_id, payload.name, payload.email, payload.age)
        if not updated:
            raise HTTPException(status_code=404, detail="User not found")
        return updated
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Email already exists")

@app.delete("/api/users/{user_id}")
def delete_user(user_id: int):
    ok = db.delete_user(user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": f"Deleted user {user_id}"}
