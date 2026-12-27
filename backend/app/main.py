import secrets,string
from decimal import Decimal
from fastapi import FastAPI,Depends,HTTPException,Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,EmailStr,Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select,func
from app.core import settings
from app.db import Base,engine,get_db
from app.models import User,Account,Transaction,Role,AccountType,Status,TxType
from app.security import hash_password,verify_password,make_token
from app.deps import current_user,admin_user
Base.metadata.create_all(bind=engine)
app=FastAPI(title="BOC 2.0 API",version="0.1.0",description="Educational banking simulator only.")
app.add_middleware(CORSMiddleware,allow_origins=[settings.frontend_origin],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
class Register(BaseModel):
    name:str=Field(min_length=2,max_length=120)
    email:EmailStr
    password:str=Field(min_length=10,max_length=128)
    account_type:AccountType=AccountType.SAVINGS
class Login(BaseModel):
    email:EmailStr
    password:str
class Money(BaseModel):
    amount:Decimal=Field(gt=0,le=1000000,max_digits=18,decimal_places=2)
    method:str
@app.get("/health")
def health(): return {"status":"ok","product":"BOC 2.0","mode":"simulation"}
@app.post("/api/v1/auth/register",status_code=201)
def register(data:Register,db:Session=Depends(get_db)):
    email=str(data.email).lower()
    if db.scalar(select(User).where(User.email==email)): raise HTTPException(409,"Email already registered")
    u=User(name=data.name.strip(),email=email,password_hash=hash_password(data.password),role=Role.CUSTOMER)
    acct="BOC"+"".join(secrets.choice(string.digits) for _ in range(12))
    try:
        db.add(u); db.flush()
        db.add(Account(user_id=u.id,account_number=acct,account_type=data.account_type,balance=Decimal("0.00")))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,"Email already registered")
    return {"message":"Account created. Please sign in.","account_number":acct}
@app.post("/api/v1/auth/login")
def login(data:Login,db:Session=Depends(get_db)):
    u=db.scalar(select(User).where(User.email==str(data.email).lower()))
    if not u or not verify_password(data.password,u.password_hash): raise HTTPException(401,"Incorrect email or password")
    if u.account and u.account.status==Status.SUSPENDED: raise HTTPException(403,"Account suspended")
    return {"access_token":make_token(u.id,u.role.value),"token_type":"bearer","user_name":u.name,"role":u.role.value}
@app.get("/api/v1/accounts/me")
def account(u:User=Depends(current_user),db:Session=Depends(get_db)):
    a=db.scalar(select(Account).where(Account.user_id==u.id))
    if not a: raise HTTPException(404,"Account not found")
    return {"account_number":a.account_number,"account_type":a.account_type.value,"status":a.status.value,"balance":str(a.balance),"currency":a.currency}
def transact(kind, data, u, db):
    a=db.scalar(select(Account).where(Account.user_id==u.id).with_for_update())
    if not a or a.status!=Status.ACTIVE: raise HTTPException(403,"Active account required")
    amount=Decimal(data.amount).quantize(Decimal("0.01"))
    if kind==TxType.WITHDRAWAL and a.balance<amount: raise HTTPException(400,"Insufficient simulated balance")
    if kind==TxType.DEPOSIT and data.method not in ["cash","cheque","dd"]: raise HTTPException(422,"Deposit method must be cash, cheque or dd")
    if kind==TxType.WITHDRAWAL and data.method not in ["atm","debit_card","credit_card","cash"]: raise HTTPException(422,"Invalid withdrawal method")
    a.balance = a.balance+amount if kind==TxType.DEPOSIT else a.balance-amount
    ref="".join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(8))
    t=Transaction(account_id=a.id,reference=ref,txn_type=kind,amount=amount,method=data.method,balance_after=a.balance)
    db.add(t); db.commit(); db.refresh(t)
    return {"reference":t.reference,"type":t.txn_type.value,"amount":str(t.amount),"method":t.method,"balance_after":str(t.balance_after),"created_at":t.created_at.isoformat()}
@app.post("/api/v1/transactions/deposit")
def deposit(data:Money,u:User=Depends(current_user),db:Session=Depends(get_db)): return transact(TxType.DEPOSIT,data,u,db)
@app.post("/api/v1/transactions/withdraw")
def withdraw(data:Money,u:User=Depends(current_user),db:Session=Depends(get_db)): return transact(TxType.WITHDRAWAL,data,u,db)
@app.get("/api/v1/transactions")
def transactions(u:User=Depends(current_user),db:Session=Depends(get_db)):
    a=db.scalar(select(Account).where(Account.user_id==u.id))
    rows=db.scalars(select(Transaction).where(Transaction.account_id==a.id).order_by(Transaction.created_at.desc()).limit(100)).all()
    return [{"reference":t.reference,"type":t.txn_type.value,"amount":str(t.amount),"method":t.method,"balance_after":str(t.balance_after),"created_at":t.created_at.isoformat()} for t in rows]
@app.get("/api/v1/admin/dashboard")
def admin_dashboard(db:Session=Depends(get_db),_:User=Depends(admin_user)):
    return {"users":db.scalar(select(func.count(User.id))) or 0,"accounts":db.scalar(select(func.count(Account.id))) or 0,"transactions":db.scalar(select(func.count(Transaction.id))) or 0,"simulated_balance_total":str(db.scalar(select(func.coalesce(func.sum(Account.balance),0))) or 0)}
@app.get("/api/v1/admin/users")
def admin_users(db:Session=Depends(get_db),_:User=Depends(admin_user)):
    return [{"id":u.id,"name":u.name,"email":u.email,"role":u.role.value,"created_at":u.created_at.isoformat()} for u in db.scalars(select(User).order_by(User.created_at.desc()).limit(200)).all()]
@app.get("/api/v1/admin/transactions")
def admin_transactions(db:Session=Depends(get_db),_:User=Depends(admin_user)):
    return [{"reference":t.reference,"account_id":t.account_id,"type":t.txn_type.value,"amount":str(t.amount),"method":t.method,"created_at":t.created_at.isoformat()} for t in db.scalars(select(Transaction).order_by(Transaction.created_at.desc()).limit(200)).all()]
