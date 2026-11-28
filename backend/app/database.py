"""Database wiring. DATABASE_URL is optional in the pre-licensing deployment."""
from __future__ import annotations
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

class Base(DeclarativeBase):
    pass

def _database_url() -> str | None:
    value = os.getenv("DATABASE_URL")
    if not value:
        return None
    # Render supplies postgres:// on some legacy instances; SQLAlchemy expects postgresql://.
    if value.startswith("postgres://"):
        value = "postgresql://" + value[len("postgres://"):]
    return value

_engine = None
_Session = None

def get_session_factory():
    global _engine, _Session
    url = _database_url()
    if not url:
        return None
    if _Session is None:
        _engine = create_engine(url, pool_pre_ping=True, pool_recycle=300)
        _Session = sessionmaker(bind=_engine, autoflush=False, expire_on_commit=False)
    return _Session

def get_db():
    factory = get_session_factory()
    if factory is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail="Database is not provisioned for this deployment.")
    db = factory()
    try:
        yield db
    finally:
        db.close()
