from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models import Account
from app.schemas import AccountCreate

def create_account(db: Session, data: AccountCreate):
    if db.query(Account).filter(Account.name == data.name).first():
        raise HTTPException(400, "Account already exists")
    
    acc = Account(name=data.name, balance=data.initial_balance)
    db.add(acc)
    db.commit()
    db.refresh(acc)
    return acc

def get_account(db: Session, account_id: int):
    acc = db.query(Account).filter(Account.id == account_id).first()
    if not acc:
        raise HTTPException(404, "Account not found")
    return acc

def list_accounts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Account).offset(skip).limit(limit).all()
