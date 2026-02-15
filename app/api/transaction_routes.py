from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import TransferRequest, TransactionResponse
from app.services import transaction_service

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post("/transfer", response_model=TransactionResponse)
def transfer(data: TransferRequest, db: Session = Depends(get_db)):
    # Defaulting to unsafe for demonstration purposes, or could be configured.
    return transaction_service.transfer_unsafe(db, data)
