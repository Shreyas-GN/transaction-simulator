from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from app.database import get_db
from app.models import Account
from app.utils.simulation_runner import run_simulation

router = APIRouter(prefix="/simulate", tags=["Simulation"])

class SimulationRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: float
    concurrent_requests: int
    strategy: Optional[str] = Field(default="optimistic", description="strategies: unsafe, optimistic, pessimistic")

@router.post("/")
def trigger_simulation(req: SimulationRequest, db: Session = Depends(get_db)):
    
    # Snapshot initial state
    acc_from = db.query(Account).filter(Account.id == req.from_account_id).first()
    acc_to = db.query(Account).filter(Account.id == req.to_account_id).first()
    
    if not acc_from or not acc_to:
        return {"error": "Accounts not found"}

    initial_state = {
        "from": float(acc_from.balance),
        "to": float(acc_to.balance)
    }

    # Execute concurrent load
    results = run_simulation(
        req.from_account_id, 
        req.to_account_id, 
        req.amount, 
        req.concurrent_requests,
        req.strategy
    )

    # Verify final state
    db.commit() # Ensure we see latest committed data from threads
    db.expire_all() # Force fresh read
    acc_from = db.query(Account).filter(Account.id == req.from_account_id).first()
    acc_to = db.query(Account).filter(Account.id == req.to_account_id).first()

    expected_traffic = results["successful"] * req.amount
    
    actual_from = float(acc_from.balance)
    actual_to = float(acc_to.balance)
    
    expected_from = initial_state["from"] - expected_traffic
    expected_to = initial_state["to"] + expected_traffic

    is_consistent = (abs(actual_from - expected_from) < 0.01) and (abs(actual_to - expected_to) < 0.01)

    return {
        "strategy": req.strategy,
        "metrics": results,
        "integrity_check": {
            "consistent": is_consistent,
            "discrepancy": {
                "from": actual_from - expected_from,
                "to": actual_to - expected_to
            },
            "balances": {
                "initial": initial_state,
                "final_actual": {"from": actual_from, "to": actual_to},
                "final_expected": {"from": expected_from, "to": expected_to}
            }
        }
    }
