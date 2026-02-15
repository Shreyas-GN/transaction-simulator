from fastapi import FastAPI
from app.database import engine, Base
from app.api import account_routes, transaction_routes, simulation_routes

# Init DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Transaction Simulator",
    description="High-concurrency banking simulation demonstrating ACID compliance and locking strategies.",
    version="1.1.0"
)

app.include_router(account_routes.router)
app.include_router(transaction_routes.router)
app.include_router(simulation_routes.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "transaction-simulator"}
