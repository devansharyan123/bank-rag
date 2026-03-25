from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .db import engine, Base, SessionLocal
from .models import User
from .schemas import UserCreate, UserLogin
from .auth import hash_password, verify_password, create_access_token
from .auth import get_current_user

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "Backend running"}

# file: app/main.py

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# file: app/main.py

app = FastAPI()

Base.metadata.create_all(bind=engine)        



# file: app/main.py

@app.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        return {"error": "User already exists"}

    hashed_pw = hash_password(user.password)

    new_user = User(
        email=user.email,
        hashed_password=hashed_pw
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User created successfully"}


# file: app/main.py

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user:
        return {"error": "User not found"}

    if not verify_password(user.password, db_user.hashed_password):
        return {"error": "Invalid password"}

    token = create_access_token({"user_id": db_user.id})

    return {"access_token": token}


@app.get("/me")
def get_me(user_id: int = Depends(get_current_user)):
    return {"message": f"Logged in user id: {user_id}"}