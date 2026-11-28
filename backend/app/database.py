from collections.abc import Generator
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.config import settings


database_url = make_url(settings.database_url)
is_serverless = bool(os.getenv("VERCEL")) or database_url.port == 6543
engine_options = {"pool_pre_ping": True}

if is_serverless:
    # Supabase's transaction pooler is designed for serverless connections.
    engine_options["poolclass"] = NullPool
    engine_options["connect_args"] = {"prepare_threshold": None}
    if "sslmode" not in database_url.query:
        database_url = database_url.update_query_dict({"sslmode": "require"})

engine = create_engine(database_url, **engine_options)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
