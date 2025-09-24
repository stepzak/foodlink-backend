from fastapi.routing import APIRouter
from services.users_service.routes import auth

users_root = APIRouter(
    prefix="/user"
)

users_root.include_router(auth.router)