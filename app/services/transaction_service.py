from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models import Account, Transaction
from app.schemas import TransferRequest
import time
import random

def get_account_or_404(db: Session, account_id: int):
    acc = db.query(Account).filter(Account.id == account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return acc

def _commit_transfer(db: Session, sender: Account, receiver: Account, amount: float):
    # Core transfer logic - reused across strategies
    sender.balance -= amount
    receiver.balance += amount
    
    tx = Transaction(
        amount=amount,
        from_account_id=sender.id,
        to_account_id=receiver.id,
        status="completed"
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx

def transfer_unsafe(db: Session, data: TransferRequest):
    """
    Standard read-modify-write without locking.
    Susceptible to Lost Update phenomena in concurrent environments.
    """
    sender = get_account_or_404(db, data.from_account_id)
    receiver = get_account_or_404(db, data.to_account_id)
    
    if sender.balance < data.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    return _commit_transfer(db, sender, receiver, data.amount)

def transfer_optimistic(db: Session, data: TransferRequest, retries: int = 5):
    """
    Uses version column for concurrency control.
    Retry logic handles contention without holding long DB locks.
    """
    for attempt in range(retries):
        try:
            sender = get_account_or_404(db, data.from_account_id)
            receiver = get_account_or_404(db, data.to_account_id)

            if sender.balance < data.amount: # quick check before update attempt
                raise HTTPException(status_code=400, detail="Insufficient funds")
            
            sender_ver = sender.version
            receiver_ver = receiver.version

            # Atomic update with version check
            # This ensures we only update if nobody else touched the row since we read it.
            res_sender = db.query(Account).filter(
                Account.id == sender.id, 
                Account.version == sender_ver
            ).update({
                Account.balance: Account.balance - data.amount,
                Account.version: sender_ver + 1
            }, synchronize_session=False)
            
            if res_sender == 0:
                db.rollback()
                time.sleep(random.uniform(0.01, 0.05)) # Jitter to prevent thundering herd
                continue

            res_receiver = db.query(Account).filter(
                Account.id == receiver.id,
                Account.version == receiver_ver
            ).update({
                Account.balance: Account.balance + data.amount,
                Account.version: receiver_ver + 1
            }, synchronize_session=False)

            if res_receiver == 0:
                # If receiver update fails, we MUST rollback sender update too.
                db.rollback() 
                time.sleep(random.uniform(0.01, 0.05))
                continue

            tx = Transaction(
                amount=data.amount,
                from_account_id=sender.id,
                to_account_id=receiver.id,
                status="completed"
            )
            db.add(tx)
            db.commit()
            db.refresh(tx)
            return tx
            
        except Exception as e:
            db.rollback()
            if isinstance(e, HTTPException): raise e
            # Only retry on operational errors not logic errors
            if attempt == retries - 1:
                raise HTTPException(409, f"Transfer failed after {retries} attempts due to contention")

def transfer_pessimistic(db: Session, data: TransferRequest):
    """
    Uses SELECT ... FOR UPDATE to lock rows.
    Prevents race conditions by serializing access at the database level.
    """
    try:
        # 1. Deadlock Prevention: Always lock resources in a consistent order.
        # Sorting IDs ensures two concurrent transfers (A->B and B->A) don't deadlock.
        first, second = sorted([data.from_account_id, data.to_account_id])
        
        # 2. Acquire Locks
        # with_for_update() adds FOR UPDATE to the SQL query
        acc1 = db.query(Account).filter(Account.id == first).with_for_update().first()
        acc2 = db.query(Account).filter(Account.id == second).with_for_update().first()
        
        if not acc1 or not acc2:
            raise HTTPException(404, "One or both accounts not found")

        # Map back to sender/receiver
        sender = acc1 if acc1.id == data.from_account_id else acc2
        receiver = acc2 if acc2.id == data.to_account_id else acc1
        
        if sender.balance < data.amount:
            raise HTTPException(400, "Insufficient funds")

        # 3. Perform Transfer
        # Since we hold the lock, no other transaction can modify these rows until we commit.
        return _commit_transfer(db, sender, receiver, data.amount)

    except Exception as e:
        db.rollback()
        raise e
