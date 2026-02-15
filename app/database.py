import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Using environment variable for Docker/Prod support, defaulting to local dev
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@127.0.0.1:5433/tx_simulator")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True, 
    echo=False # Turned off for production/benchmark noise reduction
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
