from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.api.v1.routers.auth import get_current_user
from app.core.database import get_db
from app.models.models import Users

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/{user_id}/follow")
def follow_user(user_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user["id"] == user_id:   
        raise HTTPException(status_code=400, detail="You Cannot Follow Yourself!")

    user_to_follow = db.query(Users).filter(Users.id == user_id).first() 
    if not user_to_follow:
        raise HTTPException(status_code=404, detail='User Not Found!')

    current = db.query(Users).filter(Users.id == current_user["id"]).first()
    if user_to_follow in current.following:
        raise HTTPException(status_code=400, detail='Already Following This User!')

    current.following.append(user_to_follow)
    db.commit()
    return {"detail":f"You are Now Following {user_to_follow.username}"}

@router.delete('/{user_id}/unfollow')
def unfollow_user(user_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    user_to_unfollow = db.query(Users).filter(Users.id == user_id).first()
    if not user_to_unfollow:
        raise HTTPException(status_code=404, detail="User Not Found!")

    current = db.query(Users).filter(Users.id == current_user["id"]).first()
    if user_to_unfollow not in current.following:
        raise HTTPException(status_code=400, detail="You Are Not Following This User!")

    current.following.remove(user_to_unfollow)
    db.commit()
    return {"detail": f"You Unfollowed {user_to_unfollow.username}!"}
