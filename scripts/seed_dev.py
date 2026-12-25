import asyncio
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User, Workspaces
from app.db.session import get_engine, get_session_factory

DEV_EMAIL = "dev@example.com"
DEV_WORKSPACE_NAME = "dev"


async def seed_dev(session: AsyncSession) -> tuple[uuid.UUID, uuid.UUID]:
    # create the dev user and workspace if missing. Safe to run many times
    user = await session.scalar(select(User).where(User.email == DEV_EMAIL))
    if user is None:
        user = User(email=DEV_EMAIL)
        session.add(user)
        await session.flush()  # sends the INSERT, no commit

    workspace = await session.scalar(
        select(Workspaces).where(
            Workspaces.owner_id == user.id, Workspaces.name == DEV_WORKSPACE_NAME
        )
    )
    if workspace is None:
        workspace = Workspaces(name=DEV_WORKSPACE_NAME, owner_id=user.id)
        session.add(workspace)
        await session.flush()

    await session.commit()
    print(f"user_id={user.id}")
    print(f"DEV_WORKSPACE_ID={workspace.id}")
    return user.id, workspace.id


async def main() -> None:
    async with get_session_factory()() as session:
        await seed_dev(session)
    await get_engine().dispose()  # close connections cleanly before exiting


if __name__ == "__main__":
    asyncio.run(main())