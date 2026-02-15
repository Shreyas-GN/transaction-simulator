Transaction Consistency Simulator
Requirements & Guided Build Document
1. Project Objective

Build a backend system that simulates banking transactions while ensuring:

ACID compliance

Data consistency under concurrency

Proper rollback on failure

Locking strategies (pessimistic and optimistic)

Deployment using Docker

The goal is to demonstrate backend engineering maturity, not just API creation.

2. Functional Requirements
2.1 Account Management

The system must support:

Create account

Fetch account details

Maintain balance

Maintain version number (for optimistic locking)

Each account must contain:

id (primary key)

name

balance (numeric/decimal, not float)

version (integer, default 0)

created_at (timestamp)

2.2 Fund Transfer

The system must support:

Transfer money from one account to another

Validate sufficient balance

Prevent self-transfer

Log every transaction

Maintain transaction status:

SUCCESS

FAILED

ROLLED_BACK

Each transfer must:

Begin database transaction

Lock or version-check accounts

Deduct sender balance

Credit receiver balance

Insert transaction record

Commit on success

Rollback on failure

2.3 Concurrency Simulation

The system must provide a simulation endpoint that:

Spawns multiple concurrent transfers

Tests system consistency

Logs success/failure

Validates total system balance integrity

Total money before simulation must equal total money after simulation.

If mismatch occurs, log:

"INCONSISTENCY DETECTED"

2.4 Locking Modes

The system must support three transfer modes:

No locking (for demonstration)

Pessimistic locking

Optimistic locking

The mode should be selectable via API query parameter.

2.5 Failure Injection

The system must support:

Random failure during transfer execution

Proper rollback verification

No partial data updates

2.6 Deployment

The system must:

Use PostgreSQL via Docker

Use FastAPI backend

Use docker-compose

Provide health check endpoint

Be runnable with one command

3. Non-Functional Requirements

Proper input validation

Clear logging

Clean architecture separation

No business logic in route layer

Use Decimal or Numeric for money

Use environment variables for DB config

4. Learning Objectives (While Building)

This project is not just implementation. It is a structured backend learning exercise.

Phase 1 — Database & ACID

You must understand:

ACID properties:

Atomicity

Consistency

Isolation

Durability

Why float is unsafe for money

Transaction begin / commit / rollback

Isolation levels in PostgreSQL

Before implementing transfer logic, research:

What is dirty read?

What is non-repeatable read?

What is phantom read?

Phase 2 — Concurrency

You must understand:

Race condition

Critical section

Lost update problem

Database row locking

Thread safety concepts

When simulation fails without locking, document:

What broke?

Why it broke?

Which ACID property was violated?

Phase 3 — Pessimistic Locking

You must understand:

SELECT FOR UPDATE

Row-level locks

Blocking behavior

Deadlock risk

Test:

Does concurrent transfer block?

Does consistency hold?

Document behavior.

Phase 4 — Optimistic Locking

You must understand:

Version column pattern

Compare-and-swap mechanism

Retry logic

When optimistic locking is better than pessimistic

Measure:

Failure rate

Retry frequency

Performance differences

Document tradeoffs.

Phase 5 — Failure Handling

You must understand:

Exception propagation

Transaction rollback behavior

Partial write prevention

Idempotency basics

Test:

Inject failure mid-transfer

Confirm no money loss

Confirm transaction record accuracy

Phase 6 — Clean Architecture

You must practice:

Separating route layer from business logic

Using service layer

Dependency injection

Modular code structure

Logging best practices

Ask yourself:

Can business logic run without FastAPI?

Is code reusable?

Is each file responsible for one concern?

Phase 7 — Deployment & DevOps Basics

You must understand:

Docker containers

docker-compose orchestration

Environment variables

Health checks

Container networking

Be able to explain:

Why containerize DB?

Why not run Postgres locally?

What happens if container restarts?

5. Architecture Requirements

Your project structure must follow layered architecture:

app/
  api/              → HTTP routes only
  services/         → Business logic
  models.py         → DB models
  schemas.py        → Request/response validation
  database.py       → DB configuration
  utils/            → Simulation & helpers


Rules:

No DB queries in routes

No direct SQL in API layer

All transfers must go through service layer

6. Logging Requirements

The system must log:

Transaction start

Lock acquisition

Deduction

Credit

Commit

Rollback

Failure reason

Logs must clearly indicate which transfer ID is executing.

7. Testing Requirements

You must implement at least:

Successful transfer test

Insufficient balance test

Concurrency consistency test

All tests must verify:

Total balance consistency remains intact.

8. Documentation Requirements

README must include:

Problem statement

Architecture explanation

Locking comparison

Concurrency experiment results

Lessons learned

Tradeoff analysis

9. Completion Criteria

The project is complete when:

Concurrent transfers do not corrupt balances

Locking strategies are switchable

Failures do not cause partial updates

Docker deployment works

System passes integrity validation

README explains engineering decisions clearly

10. Interview Readiness Outcome

After completion, you must be able to explain:

What is ACID?

How does isolation level affect concurrency?

Difference between optimistic and pessimistic locking?

Why PostgreSQL instead of NoSQL?

What happens if server crashes mid-transaction?

How would this scale horizontally?

If you cannot answer these clearly, revisit implementation.