from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# Get database URL
DATABASE_URL = os.getenv("DATABASE_URL")

# Create database engine (core connection)
engine = create_engine(DATABASE_URL)

# Create session factory (used for queries)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all models
Base = declarative_base()

# Dependency: gives DB session to routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()