# Transaction Consistency Simulator

[![Tests](https://github.com/Shreyas-GN/transaction-simulator/actions/workflows/test.yml/badge.svg)](https://github.com/Shreyas-GN/transaction-simulator/actions/workflows/test.yml)

**An engineering exploration into ACID compliance and concurrency control.**

---

### Why this exists
I built this project to understand *exactly* why simple database updates fail under load. "Race condition" is a term thrown around in interviews, but seeing $500 disappear because two threads read the same balance simultaneously is a different kind of lesson.

### What it does
This is a banking backend simulator that:
1.  **Creates accounts and transfers funds.**
2.  **Demonstrates "Lost Update" bugs** (via the `unsafe` strategy).
3.  **Fixes bugs** using **Optimistic Locking** (version checks) and **Pessimistic Locking** (`SELECT FOR UPDATE`).
4.  Provides a **Simulation Engine** to hammer the database with valid concurrent traffic.

### Project Structure
Refactored for maintainability and clean separation of concerns:
```
app/
├── api/          # Route handlers (thin layer)
├── services/     # Business logic & transaction boundaries
├── utils/        # Simulation engine (threading)
├── models.py     # SQLAlchemy models (Numeric types for money)
├── schemas.py    # Pydantic validation
└── main.py       # App factory
```

### Locking Strategies Explained

| Strategy | Mechanism | Best For | Tradeoff |
| :--- | :--- | :--- | :--- |
| **Unsafe** | Read-Modify-Write | Nothing prod-ready | Fast, but data corruption guaranteed under load. |
| **Optimistic** | Version column check | High-read, Low-write | Very fast, no DB locks, but high failure rate under contention. |
| **Pessimistic** | `SELECT ... FOR UPDATE` | High-value integrity | Zero data corruption, but slower due to serialization. |

### Running the Simulation

#### Option A: Using Pre-built Docker Image
```bash
# Pull from GitHub Container Registry
docker pull ghcr.io/shreyas-gn/transaction-simulator:latest

# Run with docker-compose (recommended)
docker compose up -d
```

#### Option B: Build from Source
1.  **Start the Stack**
    ```bash
    docker compose up --build
    ```
2.  **Run the Test Suite**
    ```bash
    docker compose exec app pytest
    ```
    *This runs integration tests covering all strategies.*

3.  **Manual Chaos** (via HTTP)
    POST `http://localhost:8000/simulate/`
    ```json
    {
      "from_account_id": 1,
      "to_account_id": 2,
      "amount": 1.00,
      "concurrent_requests": 50,
      "strategy": "pessimistic"
    }
    ```

### Engineering Decisions & Lessons
-   **Float vs Numeric**: Originally used `Float`, but realized floating-point math is imprecise for currency. Switched to `Numeric(12, 2)` in Postgres.
-   **Deadlocks**: Pessimistic locking caused deadlocks when two threads locked accounts A->B and B->A simultaneously. Fixed by enforcing lock acquisition order (always lock lower ID first).
-   **Optimistic Retries**: Implemented exponential backoff (jitter) for retries to prevent thundering herd problems during high contention.

### Known Limitations
-   No authentication (out of scope).
-   Simulation is thread-based, not distributed (works for this demo).

---
*Built with Python 3.11, FastAPI, and PostgreSQL 15.*
