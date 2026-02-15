# Transaction Consistency Simulator

[![Tests](https://github.com/Shreyas-GN/transaction-simulator/actions/workflows/test.yml/badge.svg)](https://github.com/Shreyas-GN/transaction-simulator/actions/workflows/test.yml)

**A hands-on exploration of database concurrency and why your money doesn't disappear at the ATM.**

---

## Why I Built This

Ever wondered why your bank doesn't lose track of your money when thousands of people are withdrawing cash simultaneously? I did too. This project started when I kept hearing "race condition" in interviews but couldn't actually *see* what that meant in practice.

So I built a banking simulator that deliberately breaks, then shows you exactly how to fix it.

## What This Does

Think of this as a crash course in database concurrency, disguised as a banking app:

- **Creates bank accounts** and lets you transfer money between them
- **Breaks spectacularly** when you hammer it with concurrent requests (the "unsafe" mode)
- **Shows you three different fixes**, from the naive approach to production-grade solutions
- **Proves it works** with automated tests that simulate real-world traffic

The best part? You can watch money literally disappear due to race conditions, then see it magically stay consistent when you apply proper locking.

## How It's Organized

I refactored this to look like actual production code, not a tutorial project:

```
app/
├── api/          # HTTP endpoints (the public interface)
├── services/     # Where the actual business logic lives
├── utils/        # Simulation engine (spawns concurrent threads)
├── models.py     # Database tables (using proper Decimal types for money)
├── schemas.py    # Request/response validation
└── main.py       # Application entry point
```

## The Three Approaches

I implemented three different strategies so you can see the tradeoffs yourself:

| Approach | How It Works | When You'd Use It | The Catch |
|----------|--------------|-------------------|-----------|
| **Unsafe** | Read balance, subtract, write back | Never in production | Blazing fast, but money vanishes under load |
| **Optimistic Locking** | Add a version number, only update if unchanged | Shopping carts, product catalogs | Great for read-heavy workloads, but retries can pile up |
| **Pessimistic Locking** | Lock the row before touching it | Bank transfers, inventory | Bulletproof consistency, but slower |

## Running It Yourself

### Quick Start (Pre-built Image)
```bash
# Grab the latest image from GitHub
docker pull ghcr.io/shreyas-gn/transaction-simulator:latest

# Fire it up
docker compose up -d
```

### Build from Scratch
```bash
# Start everything (database + API)
docker compose up --build

# Run the test suite
docker compose exec app pytest -v

# Open the interactive API docs
open http://localhost:8000/docs
```

### Try Breaking It

Hit the simulation endpoint and watch what happens:

```bash
curl -X POST http://localhost:8000/simulate/ \
  -H "Content-Type: application/json" \
  -d '{
    "from_account_id": 1,
    "to_account_id": 2,
    "amount": 1.00,
    "concurrent_requests": 50,
    "strategy": "unsafe"
  }'
```

Check the response—you'll see `"consistent": false` and money missing. Now try `"strategy": "pessimistic"` and watch it work perfectly.

## Things I Learned the Hard Way

**Float vs Decimal for Money**  
Started with `float` because it seemed simpler. Big mistake. Floating-point arithmetic is imprecise—you'll lose cents on every transaction. Switched to PostgreSQL's `Numeric(12, 2)` and Python's `Decimal` type. Your accountant will thank you.

**Deadlocks Are Real**  
Pessimistic locking worked great until two threads tried to lock accounts in opposite orders (A→B and B→A). Classic deadlock. Fixed it by always acquiring locks in sorted order (lower ID first). Simple rule, prevents infinite waiting.

**Retries Need Jitter**  
When optimistic locking fails, you retry. But if 50 threads all retry at the exact same time, you get a "thundering herd." Added random delays (jitter) between retries. Problem solved.

## What This Doesn't Do

- **No authentication** - Out of scope for a concurrency demo
- **Single-machine only** - Uses Python threads, not distributed locks (good enough for learning)
- **No real money** - Obviously. Please don't use this for actual banking.

## Tech Stack

Built with tools you'd actually use in production:
- **Python 3.11** (FastAPI for the API)
- **PostgreSQL 15** (because it handles concurrency beautifully)
- **SQLAlchemy 2.0** (ORM with proper transaction support)
- **Docker** (so you don't need to install anything)
- **pytest** (integration tests that actually hit the database)

---

**Want to see the code?** Clone it, break it, fix it differently. That's how you actually learn this stuff.

**Questions?** Open an issue. I'm still learning too.
