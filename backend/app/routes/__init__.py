from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.videos import router as videos_router

__all__ = ["auth_router", "users_router", "videos_router"]
