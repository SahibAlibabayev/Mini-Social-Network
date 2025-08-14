from sqlalchemy import Column,Integer,String,DateTime,ForeignKey,Table, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

user_follows = Table(
    'user_follows', Base.metadata,
    Column('follower_id',Integer, ForeignKey('users.id'), primary_key=True),
    Column('following_id',Integer, ForeignKey('users.id'), primary_key=True),
)

post_likes = Table(
    'post_likes', Base.metadata,
    Column('user_id',Integer, ForeignKey('users.id'), primary_key=True),
    Column('post_id',Integer, ForeignKey('posts.id'), primary_key=True),
)

class Users(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True,index=True)
    name = Column(String, index=True)
    surname = Column(String, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String, index=True)
    email = Column(String, index=True, unique=True)
    profile_image = Column(String, default="/static/images/blank-profile-picture.png")

    posts = relationship("Post",back_populates="author")

    followers = relationship(
        "Users",
        secondary = user_follows,
        primaryjoin = id == user_follows.c.following_id,
        secondaryjoin = id == user_follows.c.follower_id,
        backref="following"
    )

    liked_posts = relationship(
        "Post",
        secondary=post_likes,
        back_populates="liked_by"
    )

class Post(Base):
    __tablename__ = 'posts'
    id = Column(Integer,primary_key=True,index=True)
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    image_path = Column(String,nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'))

    author = relationship("Users", back_populates="posts")

    liked_by = relationship(
        "Users",
        secondary=post_likes,
        back_populates='liked_posts'
    )

