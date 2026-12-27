from getpass import getpass
from sqlalchemy import select
from app.db import Base,engine,SessionLocal
from app.models import User,Role
from app.security import hash_password
def main():
    Base.metadata.create_all(bind=engine)
    email=input("Admin email: ").strip().lower()
    name=input("Admin name: ").strip() or "BOC Administrator"
    password=getpass("Admin password (12+ characters): ")
    if len(password)<12: raise SystemExit("Password must be at least 12 characters.")
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email==email)): raise SystemExit("Email already exists.")
        db.add(User(name=name,email=email,password_hash=hash_password(password),role=Role.ADMIN))
        db.commit()
    print("Admin created.")
if __name__=="__main__": main()
