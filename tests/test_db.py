import uuid

import pytest
from sqlalchemy.exc import IntegrityError

from app.db.models import Documents, DocumentStatus, User, Workspaces


async def make_workspace(session) -> Workspaces:
    user = User(email=f"{uuid.uuid4()}@example.com")
    session.add(user)
    await session.flush()
    workspace = Workspaces(name="test", owner_id=user.id)
    session.add(workspace)
    await session.flush()
    return workspace


def make_document(workspace_id: uuid.UUID, content_hash: str = "abc123") -> Documents:
    return Documents(
        workspace_id=workspace_id,
        title="Labor Code 2019",
        slug="labor-code-2019",
        file_key="some/key.pdf",
        mime_type="application/pdf",
        size_bytes=1234,
        content_hash=content_hash,
    )


async def test_insert_and_read_back(session):
    workspace = await make_workspace(session)
    doc = make_document(workspace.id)
    session.add(doc)
    await session.flush()

    session.expunge_all()  # forget cached objects, so the reads below really hit the DB

    got_ws = await session.get(Workspaces, workspace.id)
    got_doc = await session.get(Documents, doc.id)
    assert got_ws is not None and got_ws.name == "test"
    assert got_doc is not None
    assert got_doc.title == "Labor Code 2019"
    assert got_doc.status == DocumentStatus.uploaded
    assert got_doc.created_at is not None


async def test_same_hash_twice_in_one_workspace_fails(session):
    workspace = await make_workspace(session)
    session.add(make_document(workspace.id, content_hash="same"))
    await session.flush()

    session.add(make_document(workspace.id, content_hash="same"))
    with pytest.raises(IntegrityError):
        await session.flush()