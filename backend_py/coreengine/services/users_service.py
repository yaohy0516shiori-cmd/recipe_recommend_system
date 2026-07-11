from backend_py.coreengine.repositories.user_repository import PostgresUserRepository
from backend_py.coreengine.basemodel.usermodel import UserModel, UserEventModel

class UserService:
    def __init__(self, db_pool: ConnectionPool):
        self.user_repo = PostgresUserRepository(db_pool=db_pool)
    
    def register_user(self, user: UserModel):
        return self.user_repo.create_user(user)

    def login_user(self, user: UserModel):
        return self.user_repo.login_user(user)

    def update_user(self, user: UserModel):
        return self.user_repo.update_user(user)
    
    def record_user_event(self, user_event: UserEventModel):
        return self.user_repo.record_user_event(user_event)