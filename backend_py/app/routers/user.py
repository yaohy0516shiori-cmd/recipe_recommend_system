from fastapi import APIRouter, Query
from backend_py.coreengine.services.users_service import UserService
from functools import lru_cache
from backend_py.app.schemas.user import UserRegisterRequest, UserLoginRequest, UserUpdateRequest, UserEventModel

router = APIRouter(prefix="/user", tags=["user"])
@lru_cache
def get_user_service():
    return UserService()
    
@router.post("/register")
def register_user(user: UserRegisterRequest):
    return get_user_service().register_user(user)

@router.post("/login")
def login_user(user: UserLoginRequest):
    return get_user_service().login_user(user)

@router.put("/update")
def update_user(user: UserUpdateRequest):
    return get_user_service().update_user(user)

@router.post("/record_event")
def record_user_event(user_event: UserEventModel):
    return get_user_service().record_user_event(user_event)