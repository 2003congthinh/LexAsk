from datetime import datetime

from sqlalchemy import DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    # Parent class of all tables

    # Default database types for Python type hints:
    #   Mapped[str]      -> TEXT
    #   Mapped[dict]     -> JSONB
    #   Mapped[datetime] -> TIMESTAMPTZ (timestamp with time zone)
    # uuid.UUID needs no entry: SQLAlchemy already maps it to Postgres UUID.

    type_annotation_map = {
        str: Text,
        dict: JSONB,
        datetime: DateTime(timezone=True),
    }