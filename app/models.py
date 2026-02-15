from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    # Engineering Decision: Using Numeric(12, 2) instead of Float. 
    # Floating point arithmetic errors are unacceptable for financial systems.
    balance = Column(Numeric(12, 2), default=0.00)
    version = Column(Integer, default=1) # For proper optimistic locking
    
    sent_transactions = relationship("Transaction", foreign_keys="[Transaction.from_account_id]", back_populates="from_account")
    received_transactions = relationship("Transaction", foreign_keys="[Transaction.to_account_id]", back_populates="to_account")

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Numeric(12, 2), nullable=False)
    from_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    to_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    status = Column(String, default="pending")
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    from_account = relationship("Account", foreign_keys=[from_account_id], back_populates="sent_transactions")
    to_account = relationship("Account", foreign_keys=[to_account_id], back_populates="received_transactions")
