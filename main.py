from typing import Annotated, Optional

from fastapi import FastAPI, status, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
# from pydantic import BaseModel
from sqlalchemy.orm import Session

import app.models.models as models
from app.api.v1.routers.auth import get_current_user
from app.api.v1.routers import auth,users,posts,likes
from app.core.database import get_db

# from app.core.config import settings

app = FastAPI()
app.mount('/static',StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

app.include_router(auth.router)
app.include_router(likes.router)
app.include_router(users.router)
app.include_router(posts.router)

# models.Base.metadata.create_all(bind=engine)


@app.get('/',response_class=HTMLResponse)
async def home(request: Request, current_user: Optional[dict] = Depends(get_current_user)):
    return templates.TemplateResponse("index.html",{
        "request": request,
        "current_user":current_user,
        "is_authenticated": current_user is not None,
        "active_page": "home"
    }, )

@app.get('/auth/login', response_class=HTMLResponse)
def get_login_page(request: Request):
    print(request)
    return templates.TemplateResponse("login.html",{"request":request, "active_page": "login"})

@app.get('/auth/register',response_class=HTMLResponse)
def get_register_page(request: Request):
    print(request)
    return templates.TemplateResponse("register.html",{"request":request,"active_page": "register"})

@app.get('/about',response_class=HTMLResponse)
def get_about_page(request: Request, current_user: Optional[dict] = Depends(get_current_user)):
    print(request)
    return templates.TemplateResponse("about.html",{
        "request":request, 
        "current_user":current_user,
        "is_authenticated": current_user is not None,
        "active_page": "about"})

@app.get('/404',response_class=HTMLResponse)
def get_about_page(request: Request):
    print(request)
    return templates.TemplateResponse("error404.html",{"request":request})

@app.get('/users',response_class=HTMLResponse)
def get_users_page(request: Request, current_user: Optional[dict] = Depends(get_current_user), db: Session = Depends(get_db)):
    print(request)
    following_ids = []
    if current_user is None:
        return RedirectResponse(url='/auth/login')
    else:
        user = db.query(models.Users).filter(models.Users.id == current_user["id"]).first()
        users_db = db.query(models.Users).filter(models.Users.id != current_user["id"]).all()
        following_ids = [u.id for u in user.following]

    return templates.TemplateResponse("users.html",{
        "request":request, 
        "current_user":current_user,
        "is_authenticated": current_user is not None,
        "active_page": "users",
        "users":users_db,
        "following_ids":following_ids})

@app.get('/contact',response_class=HTMLResponse)
def get_contact_page(request: Request, current_user: Optional[dict] = Depends(get_current_user)):
    print(request)
    return templates.TemplateResponse("contact.html",{
        "request":request, 
        "current_user":current_user,
        "is_authenticated": current_user is not None,
        "active_page": "contact"})

@app.get('/posts',response_class=HTMLResponse)
def get_posts_page(request: Request, current_user: Optional[dict] = Depends(get_current_user), db: Session = Depends(get_db)):
    print(request)
    posts_db = db.query(models.Post).all()
    return templates.TemplateResponse("posts.html",{
        "request":request, 
        "active_page": "posts",
        "current_user":current_user,
        "is_authenticated": current_user is not None,
        "posts":posts_db})

@app.get('/users/me',response_class=HTMLResponse)
def get_dashboard_page(request: Request, current_user: Optional[dict] = Depends(get_current_user), db: Session = Depends(get_db)):
    print(request)
    if current_user is None:
        return RedirectResponse(url='/auth/login')

    posts_db = db.query(models.Post).filter(models.Post.user_id == current_user["id"]).all()
    return templates.TemplateResponse(
        "dashboard.html",{
            "request":request, 
            "active_page": "dashboard", 
            "current_user":current_user,
            "is_authenticated": current_user is not None,
            "posts":posts_db
            })

@app.get('/users/{user_id}', response_class=HTMLResponse)
def get_user_page(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db)
):
    # if current_user is None:
    #     return RedirectResponse(url='/auth/login')

    posts_db = db.query(models.Post).filter(models.Post.user_id == user_id).all()
    user_db = db.query(models.Users).filter(models.Users.id == user_id).first()

    return templates.TemplateResponse(
        "user.html",
        {
            "request": request,
            "user": user_db,
            "posts": posts_db
        }
    )
