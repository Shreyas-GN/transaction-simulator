import threading
import time
from app.database import SessionLocal
from app.services import transaction_service
from app.schemas import TransferRequest

def run_simulation(from_id: int, to_id: int, amount: float, count: int, strategy: str = "unsafe"):
    """
    Spawns concurrent threads to hammer the database with transfer requests.
    """
    success = 0
    failures = 0
    errors = []
    lock = threading.Lock()

    def worker():
        nonlocal success, failures
        # New session per thread mimics real-world concurrent requests
        db = SessionLocal()
        try:
            data = TransferRequest(
                from_account_id=from_id,
                to_account_id=to_id,
                amount=amount
            )
            
            if strategy == "optimistic":
                transaction_service.transfer_optimistic(db, data)
            elif strategy == "pessimistic":
                transaction_service.transfer_pessimistic(db, data)
            else:
                transaction_service.transfer_unsafe(db, data)
            
            with lock:
                success += 1
        except Exception as e:
            with lock:
                failures += 1
                if len(errors) < 5: # Limit error log size
                    errors.append(str(e))
        finally:
            db.close()

    threads = []
    start_time = time.time()
    
    for _ in range(count):
        t = threading.Thread(target=worker)
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    return {
        "attempted": count,
        "successful": success,
        "failed": failures,
        "duration": round(time.time() - start_time, 4),
        "errors_sample": errors
    }
