from app.apis import app_router
from app.platform import create_app
from app.platform.config.settings import get_settings
from app.platform.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)

app = create_app(
    app_router,
    settings,
)
