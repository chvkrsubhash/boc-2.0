from fastapi import Depends,HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User,Role
from app.security import read_token
oauth=OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
def current_user(token:str=Depends(oauth),db:Session=Depends(get_db)):
    p=read_token(token)
    if not p or not p.get("sub"): raise HTTPException(401,"Invalid or expired session")
    u=db.get(User,p["sub"])
    if not u: raise HTTPException(401,"User not found")
    return u
def admin_user(u:User=Depends(current_user)):
    if u.role != Role.ADMIN: raise HTTPException(403,"Admin access required")
    return u
