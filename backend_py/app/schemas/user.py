from pydantic import BaseModel

class UserRegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    phone: str | None = None

class UserLoginRequest(BaseModel):
    email: str
    password: str

class UserUpdateRequest(BaseModel):
    username: str | None = None
    email: str | None = None
    password: str | None = None
    phone: str | None = None

class UserEventModel(BaseModel):
    user_id: int
    recipe_id: int | None = None
    event_type: str
    query: str | None = None
    metadata: dict | None = None
