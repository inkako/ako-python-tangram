import asyncio

from app.platform.auth.users.schemas import UserCreateSchema
from app.platform.auth.users.service import get_user_service
from app.platform.config.settings import get_settings
from app.platform.database.session import new_session
from app.platform.logging import get_logger

logger = get_logger(__name__)

settings = get_settings()
user_service = get_user_service()


async def create_first_superuser() -> None:
    """Create the first superuser."""
    try:
        name = settings.ADMIN_NAME
        email = settings.ADMIN_EMAIL
        phone = settings.ADMIN_PHONE
        username = settings.ADMIN_USERNAME
        password = settings.ADMIN_PASSWORD

        if not all([name, email, phone, username, password]):
            logger.warning("Admin configuration is incomplete. Please check environment variables.")
            return

        async with new_session() as session:
            if await user_service.user_exists(session, username):
                logger.info("Superuser %s already exists, nothing to set up", username)
                return

            user_create_schema = UserCreateSchema(
                username=username,
                password=password,
                email=email,
                phone=phone,
                name=name,
            )
            created_user = await user_service.create_user(
                session,
                user_create_schema,
                is_superuser=True,
            )
            # Keep the model out of the log: it renders the password hash.
            logger.info(
                "Superuser created successfully: id=%s, username=%s",
                created_user.id,
                created_user.username,
            )
    except Exception as e:
        logger.error("Error creating superuser: %s", e)


async def setup_initial_data():
    """Set up initial data for the application."""
    logger.info("Setting up initial data...")

    logger.info("Ensuring the first superuser exists...")
    await create_first_superuser()

    logger.info("Initial data setup completed.")


if __name__ == "__main__":
    asyncio.run(setup_initial_data())
