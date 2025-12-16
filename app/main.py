from fastapi import FastAPI, HTTPException, Depends, Response, Cookie
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from jose import jwt, JWTError
from datetime import datetime, timedelta

# ---------------- APP ----------------
app = FastAPI()

# ---------------- CONFIG ----------------
DATABASE_URL = "postgresql://<pass hint? one piece>@db.cnpfzgczdvuukiizvikv.supabase.co:5432/postgres?sslmode=require"
SECRET_KEY = "hellobruh"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ---------------- DB ----------------
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ---------------- MODEL ----------------
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String)

Base.metadata.create_all(bind=engine)

# ---------------- DEPENDENCIES ----------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(access_token: str = Cookie(None)):
    if not access_token:
        raise HTTPException(401, "No token")

    try:
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(401, "Invalid token")

# ---------------- ROUTES ----------------
@app.get("/")
def root():
    return {"message": "Backend learning in progress 🚀"}

@app.post("/login")
def login(
    data: dict,
    response: Response,
    db: Session = Depends(get_db)
):
    user = (
        db.query(User)
        .filter(
            User.username == data["username"],
            User.password == data["password"]
        )
        .first()
    )

    if not user:
        raise HTTPException(401, "Invalid credentials")

    token = jwt.encode(
        {
            "sub": user.username,
            "role": user.role,
            "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax"
    )

    return {"message": "Login successful"}

@app.get("/data")
def protected(user: dict = Depends(get_current_user)):
    return {
        "user": user["sub"],
        "role": user["role"],
        "message": "Protected data"
    }

@app.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logged out"}

@app.post("/signup")
def signup(username : str , password : str,db: Session= Depends(get_db)):
    new_user = User(
        username=username,
        password=password,
        role="user"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message":"signup done"}
    
    