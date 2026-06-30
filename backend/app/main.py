from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import engine, get_db, Base
from app.models import Blog, User
from app.schemas import BlogCreate, BlogResponse, UserCreate, UserResponse, UserLogin
from app.auth import create_access_token, get_current_user
from app.utils import hash_password, verify_password


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
        CORSMiddleware,
        allow_origins=['http://localhost:4200'],
        allow_credentials = True,
        allow_methods = ['*'],
        allow_headers = ['*']
    )


@app.post('/register', response_model= UserResponse, status_code=201)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail='Email already Registered'
        )
    
    hashed_password = hash_password(user.password)

    new_user = User(
        name = user.name,
        email = user.email,
        password = hashed_password
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception as e:
        db.rollback()
        print("ERROR:", e)   # This prints the actual error in the terminal
        raise HTTPException(
        status_code=500,
        detail=str(e)
    )

    return new_user

@app.post('/login')
def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
    ):

    db_user = db.query(User).filter(User.email == form_data.username).first()
    
    if not db_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid user or Password"
        )
    is_valid = verify_password(
        form_data.password,
        db_user.password
    )

    if not is_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    
    access_token = create_access_token(
        data={
            'sub': db_user.email
        }
    )

    return {
        'access_token': access_token,
        'token_type': 'bearer'
    }


@app.post('/blogs', response_model=BlogResponse)
def create_blog(blog: BlogCreate, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    new_blog = Blog(title=blog.title, content=blog.content, user_id=current_user.id)
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return new_blog


@app.get('/blogs', response_model=list[BlogResponse])
def get_blogs(db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    blogs = db.query(Blog).filter(Blog.user_id == current_user.id).all()
    return blogs

@app.get('/blogs/{blog_id}', response_model= BlogResponse)
def get_blog(blog_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if blog.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this blog")
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    return blog

@app.put('/blogs/{blog_id}', response_model= BlogResponse)
def update_blog(blog_id: int, blog: BlogCreate, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    db_blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not db_blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if db_blog.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this blog")
    for key, value in blog.model_dump().items():
        setattr(db_blog, key, value)
    db.commit()
    db.refresh(db_blog)
    return db_blog

@app.delete('/blogs/{blog_id}')
def delete_blog(blog_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    db_blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not db_blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if db_blog.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this blog")
    db.delete(db_blog)
    db.commit()
    return {'message': 'Blog deleted successfully'}




