from pydantic import BaseModel, Field, model_validator, ConfigDict
from typing import Optional
from decimal import Decimal
from datetime import datetime

class AccountCreate(BaseModel):
    name: str = Field(..., min_length=1)
    initial_balance: Decimal = Field(default=0.0, ge=0) # Pydantic converts float/int to Decimal

class AccountResponse(BaseModel):
    id: int
    name: str
    balance: Decimal

    model_config = ConfigDict(from_attributes=True)

class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: Decimal = Field(..., gt=0)

    @model_validator(mode='after')
    def check_self_transfer(self) -> 'TransferRequest':
        if self.from_account_id == self.to_account_id:
            raise ValueError('Cannot transfer to self')
        return self

class TransactionResponse(BaseModel):
    id: int
    amount: Decimal
    from_account_id: Optional[int]
    to_account_id: Optional[int]
    status: str
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)
