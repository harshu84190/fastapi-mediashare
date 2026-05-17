from pydantic import BaseModel, EmailStr
from datetime import datetime

# --- USER SCHEMAS ---

# 1. Inbound: What we need to register
class UserCreate(BaseModel):
    email: EmailStr
    password: str

# 2. Inbound: What we need to login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# 3. Outbound: What we show the world (Notice: no password here!)
class UserOut(BaseModel):
    id: str
    email: EmailStr
    
    class Config:
        from_attributes = True # Critical for SQLAlchemy compatibility

# 4. Outbound: The JWT response after successful login
class Token(BaseModel):
    access_token: str
    token_type: str


# --- POST SCHEMAS ---

# 5. Inbound: Only the text. The URL and ID are handled by the server.
class PostCreate(BaseModel):
    caption: str

# 6. Outbound: The full post details for the Feed
class PostOut(BaseModel):
    id: str
    caption: str
    image_url: str
    media_type: str          # "image" or "video"
    created_at: datetime
    owner_id: str
    
    # Nest the UserOut schema directly inside!
    owner: UserOut 

    class Config:
        from_attributes = True