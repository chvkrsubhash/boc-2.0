from datetime import datetime,timedelta,timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.core import settings
pwd=CryptContext(schemes=["argon2"],deprecated="auto")
def hash_password(p): return pwd.hash(p)
def verify_password(p,h): return pwd.verify(p,h)
def make_token(uid,role):
    exp=datetime.now(timezone.utc)+timedelta(minutes=settings.access_token_minutes)
    return jwt.encode({"sub":uid,"role":role,"exp":exp},settings.secret_key,algorithm="HS256")
def read_token(token):
    try: return jwt.decode(token,settings.secret_key,algorithms=["HS256"])
    except JWTError: return None
