from app.platform.database.session import dispose_engine


async def close_database() -> None:
    await dispose_engine()
