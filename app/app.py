from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from sqlalchemy.orm import joinedload # Add this to your SQLAlchemy imports

from fastapi.security import OAuth2PasswordRequestForm
from .database import get_db, engine
from . import models, schemas, utils, database , auth
from fastapi import File, UploadFile, Form
from . import images

app = FastAPI()

# --- DATABASE STARTUP ---
@app.on_event("startup")
async def startup():
    async with database.engine.begin() as conn:
        # Build tables if they don't exist
        await conn.run_sync(models.Base.metadata.create_all)

@app.post("/register", response_model=schemas.UserOut) # Use your 'Out' schema!
async def register_user(user_data: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    
    # 1. Check if user already exists
    query = select(models.Users).where(models.Users.email == user_data.email)
    result = await db.execute(query)
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. Hash the password
    hashed_pwd = utils.hash_password(user_data.password)

    # 3. Create the Database Model (The SQLAlchemy object)
    new_user = models.Users(
        email=user_data.email.lower(),
        hashed_password=hashed_pwd
    )

    # 4. Save to Database
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user) # Get the generated ID back from the DB

    return new_user



@app.post("/login", response_model=schemas.Token)
async def login(
    user_credentials: OAuth2PasswordRequestForm = Depends(), 
    db: AsyncSession = Depends(database.get_db)
):
    
    # 1. Fetch user by email (Note: OAuth2 strictly uses the field name 'username', 
    # but we will just type our email into that box on the frontend)
    query = select(models.Users).where(models.Users.email == user_credentials.username)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    # 2. Check existence and verify password
    if not user or not utils.verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # 3. Generate the Token
    access_token = auth.create_access_token(data={"user_id": user.id})

    # 4. Return as per 'Token' schema
    return {"access_token": access_token, "token_type": "bearer"}

from .auth import get_current_user # Adjust import based on your file names

@app.get("/users/me")
async def read_users_me(current_user: models.Users = Depends(get_current_user)):
    # If the token is valid, it will return the user's email.
    return {"id": current_user.id, "email": current_user.email}



@app.post("/upload", response_model=schemas.PostOut)
async def create_post(
    # 1. We use Form() and File() instead of a Pydantic schema for multipart data
    caption: str = Form(...),
    file: UploadFile = File(...),
    
    # 2. The Gatekeeper: Must have a valid token to proceed
    current_user: models.Users = Depends(auth.get_current_user), 
    
    # 3. Database connection
    db: AsyncSession = Depends(database.get_db)
):
    
    # 4. Read the file bytes asynchronously
    file_bytes = await file.read()

    # 5. Determine media type — check content_type first, fall back to extension
    #    (browsers often send empty content_type for .mov and similar files)
    VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".3gp"}
    IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"}

    content_type = file.content_type or ""
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if file.filename and "." in file.filename else ""

    if content_type.startswith("video/") or ext in VIDEO_EXTENSIONS:
        media_type = "video"
    elif content_type.startswith("image/") or ext in IMAGE_EXTENSIONS:
        media_type = "image"
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext or content_type}'. Allowed: images (jpg, png, webp…) and videos (mp4, mov, avi…)."
        )

    # 6. Send to ImageKit
    try:
        safe_filename = f"user_{current_user.id}_{file.filename}"
        ik_data = images.upload_image_to_cloud(file_bytes, safe_filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    # 7. Save the Post to your Database
    new_post = models.Posts(
        caption=caption,
        image_url=ik_data["url"],
        image_file_id=ik_data["file_id"],
        media_type=media_type,
        owner_id=current_user.id
    )
    
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    
    return new_post

@app.get("/feed", response_model=list[schemas.PostOut])
async def get_feed(
    db: AsyncSession = Depends(database.get_db),
    limit: int = 10,  # Default to 10 posts per request
    skip: int = 0     # Number of posts to skip (for page 2, 3, etc.)
):
    """
    Fetches the global feed of posts, ordered by newest first.
    """
    # Build the query: Select all posts, order by newest, apply pagination
    query = (
        select(models.Posts)
        .options(joinedload(models.Posts.owner))
        .order_by(models.Posts.created_at.desc())
        .limit(limit)
        .offset(skip)
    )
    
    # Execute and extract the results
    result = await db.execute(query)
    posts = result.scalars().all()
    
    return posts
from fastapi import status

@app.delete("/posts/{post_id}", status_code=status.HTTP_200_OK)
async def delete_post(
    post_id: str,
    current_user: models.Users = Depends(auth.get_current_user),
    db: AsyncSession = Depends(database.get_db)
):
    # 1. Find the post
    query = select(models.Posts).where(models.Posts.id == post_id)
    result = await db.execute(query)
    post = result.scalar_one_or_none()
    
    # 2. Verify it exists
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # 3. Verify Ownership
    if str(post.owner_id) != str(current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized to delete this post")
    
    # 4. Destroy the image in the cloud to prevent storage leaks
    try:
        images.delete_image_from_cloud(post.image_file_id)
    except Exception as e:
        # If ImageKit fails, we stop the deletion and tell the user
        raise HTTPException(status_code=500, detail=f"Failed to delete cloud image: {e}")
    
    # 5. Destroy the database record
    await db.delete(post)
    await db.commit()
    
    # 6. Return success
    return {"message": "Post and image successfully deleted"}