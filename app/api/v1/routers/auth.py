from datetime import datetime, timedelta
from typing import Annotated, Optional
from PIL import Image

from fastapi import APIRouter, Depends, HTTPException, Request, Response,Form, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr
from starlette import status
from sqlalchemy.orm import Session

from app.api.deps import get_db, db_dependency
from app.models.models import Users
from app.core.config import settings

router = APIRouter(prefix='/auth',tags=["auth"])
SECRET_KEY = settings.JWT_SECRET_KEY
ALGORITHM = settings.JWT_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

bcrypt_context = CryptContext(schemes=["bcrypt"],deprecated="auto")

# class RegisterRequest(BaseModel):
#     username: str
#     email: EmailStr
#     password: str
#     name: str
#     surname: str
    
# class LoginRequest(BaseModel):
#     username: str
#     email: EmailStr 
#     password: str

# class CreateUserRequest(BaseModel):
#     username: str
#     password: str
#     email: str

class Token(BaseModel):
    access_token: str
    token_type:str

@router.post('/register',status_code=status.HTTP_201_CREATED)
async def register_user(
    username: str = Form(...), 
    email: EmailStr = Form(...),
    password: str = Form(),
    name: str = Form(...),
    surname: str = Form(...),
    profile_image: UploadFile = File(None),
    db: Session = Depends(get_db), 
):    
    user_by_username = db.query(Users).filter(Users.username == username).first()
    if user_by_username:
        raise HTTPException(status_code=400,detail="Username Already Registered!")

    user_by_email = db.query(Users).filter(Users.email == email).first()
    if user_by_email:
        raise HTTPException(status_code=400,detail="Email Already Registered!")
    
    # Saving Profile Photo
    image_path = "/static/images/blank-profile-picture.png"
    if profile_image and profile_image.filename.strip():
        import os
        import mimetypes
        from uuid import uuid4

        UPLOAD_DIR = "static/uploads"
        if not os.path.exists(UPLOAD_DIR):
            os.makedirs(UPLOAD_DIR, exist_ok=True)

        _ , ext = os.path.splitext(profile_image.filename)
        if not ext:
            guessed_ext = mimetypes.guess_extension(profile_image.content_type)
            ext = guessed_ext if guessed_ext else ''

        unique_filename =f"{uuid4()}{ext}"
        file_location = os.path.join(UPLOAD_DIR,unique_filename)

        try:
            image = Image.open(profile_image.file)
            if image.mode in ("RGBA", "P"):
                image = image.convert("RGB")

            image.thumbnail((475,475))

            if image.size[0] < 475 or image.size[1] < 475:
                image = image.resize((475,475), Image.Resampling.LANCZOS)

            width, height = image.size
            left = (width - 475) / 2
            top = (height - 475) / 2
            right = (width + 475) / 2
            bottom = (height + 475) / 2
            image = image.crop((left, top, right, bottom))

            image.save(file_location)

        except Exception as e:
            raise HTTPException(status_code=400,detail=f"Invalid image file: {str(e)}")

        image_path = f"/static/uploads/{unique_filename}"

    # Pass Hashing
    hashed_password = bcrypt_context.hash(password)

    new_user = Users(
        username = username,
        email = email,
        hashed_password = hashed_password,
        name = name,
        surname = surname,
        profile_image = image_path
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"username": new_user.username, "email":new_user.email, "message": "User Registered Successfully!"}


@router.post('/',status_code=status.HTTP_201_CREATED)
def authenticate_user(username:str, password: str, db):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password,user.hashed_password):
        return False
    return user

def create_access_token(username: str, user_id: int, expires_delta: timedelta):
    encode = {"sub":username, "id":user_id}
    expires = datetime.now() + expires_delta
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(request:Request) -> Optional[dict]:
    token = request.cookies.get("access_token")
    if not token:
        return None
    
    try:
        payload = jwt.decode(token, SECRET_KEY,algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: str = payload.get("id")
        if username is None or user_id is None:
            return None
        return {"username":username,"id":user_id}
    except JWTError: 
        return None

@router.post("/login",response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    user = authenticate_user(form_data.username,form_data.password,db)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Username or Password!"
        )
    username = user.username
    user_id = user.id

    token = create_access_token(username,user_id,timedelta(minutes=50   ))

    response = RedirectResponse(url='/', status_code=303)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=60 * 20,
        expires=60 * 20,
        secure=False,
        samesite="lax"
    )
    return response

@router.get('/logout')
async def logout(response: Response):
    response = RedirectResponse(url='/', status_code=303)
    response.delete_cookie(key="access_token")
    return response

@router.get("/me")
async def read_current_user(current_user: Annotated[dict, Depends(get_current_user)], db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.id == current_user["id"]).first() 
    if not user:
        raise HTTPException(status_code=404,detail="User Not Found!")

    return {
        "id":user.id,
        "username":user.username,
        "email":user.email,
        "name":user.name,
        "surname":user.surname,
    }

