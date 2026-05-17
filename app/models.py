import uuid 
from sqlalchemy import Column, String, ForeignKey,DateTime,Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()

class Users(Base):
    __tablename__ = "users"
    
    id = Column(String,primary_key=True, default= lambda: str(uuid.uuid4()))
    email = Column(String,unique=True,index = True,nullable=False)
    hashed_password = Column(String,nullable=False)

    posts = relationship("Posts", back_populates="owner")
      
class Posts(Base):
    __tablename__ = "posts"

    id = Column(String, primary_key=True,default= lambda: str(uuid.uuid4()))
    caption = Column(String)
    image_url = Column(String)
    image_file_id = Column(String, nullable=False)
    media_type = Column(String, default="image", nullable=False)  # "image" or "video"
    created_at = Column(DateTime, default=datetime.utcnow)


    owner_id = Column(String,ForeignKey("users.id"))

    owner = relationship("Users", back_populates="posts")