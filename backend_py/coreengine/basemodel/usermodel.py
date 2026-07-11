from dataclasses import dataclass
from datetime import datetime

@dataclass
class UserModel:
    user_id: int
    username: str
    email: str
    password: str
    phone: str | None = None
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()

    
@dataclass
class UserEventModel:
    user_id: int
    recipe_id: int | None = None
    event_type: str
    query: str | None = None
    metadata: dict | None = None
