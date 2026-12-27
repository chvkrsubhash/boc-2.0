import enum, uuid
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import String, DateTime, ForeignKey, Numeric, Enum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base
def uid(): return str(uuid.uuid4())
def now(): return datetime.now(timezone.utc)
class Role(str, enum.Enum): CUSTOMER="customer"; ADMIN="admin"
class AccountType(str, enum.Enum): SAVINGS="savings"; CURRENT="current"
class Status(str, enum.Enum): ACTIVE="active"; SUSPENDED="suspended"; CLOSED="closed"
class TxType(str, enum.Enum): DEPOSIT="deposit"; WITHDRAWAL="withdrawal"
class User(Base):
    __tablename__="users"
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    name: Mapped[str]=mapped_column(String(120))
    email: Mapped[str]=mapped_column(String(255),unique=True,index=True)
    password_hash: Mapped[str]=mapped_column(String(255))
    role: Mapped[Role]=mapped_column(Enum(Role),default=Role.CUSTOMER)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    account: Mapped["Account"]=relationship(back_populates="user",uselist=False)
class Account(Base):
    __tablename__="accounts"
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    user_id: Mapped[str]=mapped_column(ForeignKey("users.id"),unique=True,index=True)
    account_number: Mapped[str]=mapped_column(String(20),unique=True,index=True)
    account_type: Mapped[AccountType]=mapped_column(Enum(AccountType))
    status: Mapped[Status]=mapped_column(Enum(Status),default=Status.ACTIVE)
    balance: Mapped[Decimal]=mapped_column(Numeric(18,2),default=Decimal("0.00"))
    currency: Mapped[str]=mapped_column(String(3),default="INR")
    user: Mapped[User]=relationship(back_populates="account")
class Transaction(Base):
    __tablename__="transactions"
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    account_id: Mapped[str]=mapped_column(ForeignKey("accounts.id"),index=True)
    reference: Mapped[str]=mapped_column(String(8),unique=True,index=True)
    txn_type: Mapped[TxType]=mapped_column(Enum(TxType))
    amount: Mapped[Decimal]=mapped_column(Numeric(18,2))
    method: Mapped[str]=mapped_column(String(30))
    balance_after: Mapped[Decimal]=mapped_column(Numeric(18,2))
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
