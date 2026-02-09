from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

import db

app = FastAPI(title="Blog API (FastAPI + SQLite)")

# Allow Angular dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    db.init_db_and_seed()

class BlogIn(BaseModel):
    title: str
    content: str

class BlogOut(BaseModel):
    id: int
    title: str
    content: str
    created_at: str
    updated_at: str

@app.get("/api/blogs", response_model=List[BlogOut])
def get_blogs():
    return db.list_blogs()

@app.post("/api/blogs", response_model=BlogOut, status_code=201)
def create_blog(payload: BlogIn):
    return db.create_blog(payload.title, payload.content)

@app.put("/api/blogs/{blog_id}", response_model=BlogOut)
def update_blog(blog_id: int, payload: BlogIn):
    updated = db.update_blog(blog_id, payload.title, payload.content)
    if not updated:
        raise HTTPException(status_code=404, detail="Blog not found")
    return updated

@app.delete("/api/blogs/{blog_id}")
def delete_blog(blog_id: int):
    ok = db.delete_blog(blog_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Blog not found")
    return {"message": f"Deleted blog {blog_id}"}
