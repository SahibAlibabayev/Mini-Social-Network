from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.api.v1.routers.auth import get_current_user
from app.core.database import get_db
from app.models.models import Users, Post

router = APIRouter(prefix="/posts", tags=["likes"])

@router.post("/{post_id}/like")
def like_post(post_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user is None:
        raise HTTPException(status_code=404, detail="User Not Found!")

    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post Not Found!")

    user = db.query(Users).filter(Users.id == current_user['id']).first()
    post.liked_by.append(user)
    db.commit()

    return {'likes_count': len(post.liked_by), 'liked': True}


@router.delete("/{post_id}/like")
def unlike_post(post_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Login Required!")

    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post Not Found!")

    user = db.query(Users).filter(Users.id == current_user['id']).first()
    if user in post.liked_by:
        post.liked_by.remove(user)
        db.commit()

    return {'likes_count': len(post.liked_by), 'liked': False}


