import uuid
from datetime import datetime
from enum import Enum

from pgvector.sqlalchemy import Vector
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Index, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from app.core.settings import get_settings
from app.db.base import Base

# whenever this file change:
# run "alembic revision --autogenerate -m "initial schema"", review the file, then run "alembic upgrade head" 
# "alembic downgrade head" will removes all tables, dev user and work space. If have to resort to this, exc downgrade then upgrade then "python -m scripts.seed_dev" to create all again with new ids. Copy the new DEV_WORKSPACE_ID into .env

# Values for status columns
class DocumentStatus(str, Enum):  # Python 3.10. -> (str, Enum) instead of StrEnum
    uploaded = "uploaded"
    processing = "processing"
    ready = "ready"
    failed = "failed"

class JobState(str, Enum):
    queued = "queued"
    running = "running"
    done = "done"
    failed = "failed"


# Tables
class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str | None] 
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class Workspaces(Base):
    __tablename__ = "workspaces"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str]
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class Documents(Base):
    __tablename__ = "documents"
    # The same file (same hash) can't be uploaded twice into one workspace.
    __table_args__ = (UniqueConstraint("workspace_id", "content_hash"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id"))
    title: Mapped[str]
    slug: Mapped[str]
    file_key: Mapped[str]
    mime_type: Mapped[str]
    size_bytes: Mapped[int]
    content_hash: Mapped[str]
    status: Mapped[DocumentStatus] = mapped_column(             # Use the status class above
        SAEnum(DocumentStatus, native_enum=False, length=20),
        default=DocumentStatus.uploaded,
    )
    error: Mapped[str | None]
    index_version: Mapped[int] = mapped_column(default=1)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class Jobs(Base):
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"))
    state: Mapped[JobState] = mapped_column(                    # Use the status class above
        SAEnum(JobState, native_enum=False, length=20),
        default=JobState.done,
    )
    attempt: Mapped[int] = mapped_column(default=0)
    locked_until: Mapped[datetime | None]
    last_error: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class Chunks(Base):
    __tablename__ = "chunks"
    __table_args__ = (Index("ix_chunks_workspace_document", "workspace_id", "document_id"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"))
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspaces.id"))
    ordinal: Mapped[int]
    text: Mapped[str]
    meta: Mapped[dict] = mapped_column(JSONB, default=dict)
    token_count: Mapped[int]
    embedding: Mapped[list[float]] = mapped_column(
        Vector(get_settings().embedding_dim)
    )
    embedding_model: Mapped[str]
    index_version: Mapped[int] = mapped_column(default=1)


