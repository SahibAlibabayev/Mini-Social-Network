from fastapi import APIRouter, Depends, UploadFile,File,Form, Request, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.orm import Session
import os
from app.core.database import get_db
from app.models.models import Post,Users
from app.api.v1.routers.auth import get_current_user
from fastapi.templating import Jinja2Templates
from PIL import Image

router = APIRouter(prefix="/posts",tags=["posts"])
templates = Jinja2Templates(directory="templates")

UPLOAD_DIR = 'static/uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)


# Frontend Routes
@router.get('/dashboard', response_class=HTMLResponse)
def get_dashboard(request:Request, db: Session = Depends(get_db), current_user: Users = Depends(get_current_user)):
    user_posts = db.query(Post).filter(Post.user_id == current_user["id"]).all()
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "current_user": current_user, "posts": user_posts}
    )

@router.get('/all', response_class=HTMLResponse)
def get_all_posts(request: Request, db: Session = Depends(get_db)):
    all_posts = db.query(Post).all()
    return templates.TemplateResponse(
        "posts.html",
        {"request":request, "posts":all_posts}
    )

# Photos and Uploading endpoint
@router.post('/upload')
def upload_post(
    request: Request,
    content: str = Form(...),
    file: UploadFile = File(...),
    db:Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    image_path = None
    if file:
        import os
        import shutil
        from uuid import uuid4

        UPLOAD_DIR = 'static/uploads'
        if not os.path.exists(UPLOAD_DIR):
            os.makedirs(UPLOAD_DIR)

        temp_filename = f"temp_{uuid4()}"
        temp_filepath = os.path.join(UPLOAD_DIR, temp_filename)
        with open(temp_filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        with Image.open(temp_filepath) as img:
            img = img.convert("RGB")  
            img = img.resize((475, 475), Image.LANCZOS)  
            
            new_filename = f"{uuid4()}.jpg"
            new_filepath = os.path.join(UPLOAD_DIR, new_filename)
            img.save(new_filepath, quality=95)

        os.remove(temp_filepath)

        image_path = f"/static/uploads/{new_filename}"

    post = Post(content=content, user_id=current_user["id"])
    if image_path:
        setattr(post, "image_path", image_path)

    db.add(post)
    db.commit()
    db.refresh(post)

    return RedirectResponse(url="/users/me", status_code=303)

@router.post('/{post_id}/delete')
def delete_post(post_id: int, db: Session = Depends(get_db), current_user: Users = Depends(get_current_user)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail='Post Not Found!')
    if post.user_id != current_user['id']:
        raise HTTPException(status_code=403, detail="You Dont Have Permission to Delete This Post!")   
    db.delete(post)
    db.commit()
    return RedirectResponse(url='/users/me', status_code=303)


# API CRUD Routes
# class PostCreate(BaseModel):
#     content: str

# class PostUpdate(BaseModel):
#     content: str

# class PostOut(BaseModel):
#     id: int
#     content: str
#     author_id: int

#     class Config:
#         orm_mode = True

# @router.get('/',response_model=List[PostOut])
# def get_posts(db:Session = Depends(get_db)):
#     return db.query(Post).all()

# @router.post('/',response_model=PostOut)
# def create_post(post_data: PostCreate, db: Session = Depends(get_db), current_user: Users = Depends(get_current_user)):
#     post = Post(content=post_data.content, user_id = current_user.id)
#     db.add(post)
#     db.commit()
#     db.refresh(post)
#     return post

# @router.get('/{post_id}',response_model=PostOut)
# def get_post(post_id: int, db: Session = Depends(get_db)):
#     post = db.query(Post).filter(Post.id == post_id).first()
#     if not post:
#         raise HTTPException(status_code=404, detail="Post Not Found!")
#     return post

# @router.put('/{post_id}',response_model=PostOut)
# def update_post(post_id:int, post_data: PostUpdate, db: Session = Depends(get_db), current_user: Users = Depends(get_current_user)):
#     post = db.query(Post).filter(Post.id == post_id).first()
#     if not post:
#         raise HTTPException(status_code=404, detail="Post Not Found!")
#     if post.user_id != current_user.id:
#         raise HTTPException(status_code=403, detail="You Dont Have Permission to Update This Post!")
#     post.content = post_data.content
#     db.commit()
#     db.refresh(post)
#     return post










