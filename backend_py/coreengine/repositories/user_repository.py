from backend_py.coreengine.repositories.base_repository import UserRepository
from backend_py.coreengine.basemodel.usermodel import UserModel, UserEventModel
from backend_py.coreengine.db.postgre import get_connection


class PostgresUserRepository(UserRepository):
    def __init__(self, db_pool):
        self.db_pool = db_pool

    def to_user_dict(self, user_model: UserModel) -> dict:
        return {
            "user_id": user_model.user_id,
            "username": user_model.username,
            "email": user_model.email,
            "password": user_model.password,
            "phone": user_model.phone,
            "created_at": user_model.created_at,
            "updated_at": user_model.updated_at
        }

    def to_user_model(self, data: dict) -> UserModel:
        return UserModel(
            user_id=data.get("user_id"),
            username=data.get("username"),
            email=data.get("email"),
            password=data.get("password"),
            phone=data.get("phone"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"))

    def get_user_by_id(self, user_id: int) -> UserModel:
        with self.db_pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
                columns = [desc.name for desc in cur.description]
                row = cur.fetchone()
                if row is None:
                    return None
                return self.to_user_model(dict(zip(columns, row)))
    
    def create_user(self, user: UserModel) -> UserModel:
        with self.db_pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO users (username, email, password, phone) VALUES (%s, %s, %s, %s) RETURNING username, email, password, phone, created_at", 
                (user.username, user.email, user.password, user.phone))
                conn.commit()
                columns = [desc.name for desc in cur.description]
                return self.to_user_model(dict(zip(columns, cur.fetchone())))

    def login_user(self, user: UserModel) -> UserModel:
        with self.db_pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE email = %s AND password = %s", (user.email, user.password))
                columns = [desc.name for desc in cur.description]
                row = cur.fetchone()
                if row is None:
                    return None
                return self.to_user_model(dict(zip(columns, row)))
            
    def update_user(self, user: UserModel) -> UserModel:
        with self.db_pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE users SET username = %s, email = %s, password = %s, phone = %s WHERE user_id = %s", (user.username, user.email, user.password, user.phone, user.user_id))
                conn.commit()
                return user
    
    def to_user_event_dict(self, user_event: UserEventModel) -> dict:
        return {
            "user_id": user_event.user_id,
            "recipe_id": user_event.recipe_id,
            "event_type": user_event.event_type,
            "query": user_event.query,
            "metadata": user_event.metadata
        }
    def to_user_event_model(self, data: dict) -> UserEventModel:
        return UserEventModel(
            user_id=data.get("user_id"),
            recipe_id=data.get("recipe_id"),
            event_type=data.get("event_type"),
            query=data.get("query"),
            metadata=data.get("metadata"))

    def record_user_event(self, user_event: UserEventModel) -> UserEventModel:
        with self.db_pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO user_events (user_id, recipe_id, event_type, query, metadata) VALUES (%s, %s, %s, %s, %s)", (user_event.user_id, user_event.recipe_id, user_event.event_type, user_event.query, user_event.metadata))
                conn.commit()
                return user_event
