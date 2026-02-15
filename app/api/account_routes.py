from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import AccountCreate, AccountResponse
from app.services import account_service

router = APIRouter(prefix="/accounts", tags=["Accounts"])

@router.post("/", response_model=AccountResponse, status_code=201)
def create(account: AccountCreate, db: Session = Depends(get_db)):
    return account_service.create_account(db, account)

@router.get("/{account_id}", response_model=AccountResponse)
def get(account_id: int, db: Session = Depends(get_db)):
    return account_service.get_account(db, account_id)

@router.get("/", response_model=list[AccountResponse])
def list_all(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return account_service.list_accounts(db, skip, limit)
